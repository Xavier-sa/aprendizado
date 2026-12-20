<?php
declare(strict_types=1);

header('Content-Type: text/html; charset=UTF-8');

function ler(string $arquivo): string
{
    return str_replace("\r\n", "\n", file_get_contents($arquivo));
}

function questoes(): array
{
    $resultado = [];
    foreach (glob(__DIR__ . '/informatica/[0-9]*.md') as $arquivo) {
        [$corpo, $gabarito] = array_pad(explode('## Gabarito comentado', ler($arquivo), 2), 2, '');
        preg_match_all('/^### (INF-[\w-]+) — ([^\n]+)\n+([\s\S]+?)(?=^#|\z)/m', $corpo, $blocos, PREG_SET_ORDER);
        preg_match_all('/^\d+\. \*\*([A-D])\.\*\* (.+(?:\n +.+)*)/m', $gabarito, $respostas, PREG_SET_ORDER);
        foreach ($blocos as $i => [, $id, $titulo, $bloco]) {
            $partes = preg_split('/\b([A-D])\)\s+/', trim(preg_replace('/\s+/', ' ', $bloco)), -1, PREG_SPLIT_DELIM_CAPTURE);
            $opcoes = [];
            for ($j = 1; $j < count($partes); $j += 2) {
                $opcoes[$partes[$j]] = trim($partes[$j + 1]);
            }
            if (count($opcoes) !== 4 || !isset($respostas[$i])) {
                throw new RuntimeException("Revise as alternativas e o gabarito de {$id}.");
            }
            $resultado[] = [
                'id' => $id,
                'titulo' => $titulo,
                'enunciado' => trim($partes[0]),
                'opcoes' => $opcoes,
                'correta' => $respostas[$i][1],
                'comentario' => preg_replace('/\s+/', ' ', $respostas[$i][2]),
            ];
        }
    }
    return $resultado;
}

function escapar(string $texto): string
{
    return htmlspecialchars($texto, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
}

$doc = $_GET['doc'] ?? null;
if ($doc === null) {
    $dados = json_encode(questoes(), JSON_HEX_TAG | JSON_UNESCAPED_UNICODE | JSON_THROW_ON_ERROR);
    $menu = preg_replace_callback(
        '~href="/([a-zA-Z/-]+\.md)"~',
        static fn (array $link): string => 'href="?doc=' . rawurlencode($link[1]) . '"',
        ler(__DIR__ . '/menu.html'),
    );
    echo str_replace('type="application/json">[]', 'type="application/json">' . $dados, $menu);
    exit;
}

$arquivo = is_string($doc) && preg_match('~\A(?:[a-z-]+/)?[a-zA-Z0-9-]+\.md\z~', $doc)
    ? realpath(__DIR__ . '/' . $doc) : false;
if (!$arquivo || !str_starts_with($arquivo, __DIR__ . DIRECTORY_SEPARATOR) || !is_file($arquivo)) {
    http_response_code(404);
    exit('Documento não encontrado.');
}
?>
<!doctype html>
<html lang="pt-BR">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Material de estudo</title>
<style>
  body { font: 1rem/1.6 system-ui, sans-serif; max-width: 52rem; margin: 2rem auto; padding: 0 1rem; }
  main { white-space: pre-wrap; }
  main img { max-width: 100%; height: auto; }
  h1, h2, h3 { margin-bottom: 0; }
</style>
<nav><a href="?">Menu de estudos</a> · <a href="?doc=QUESTOES.md">Questões por tópico</a></nav>
<main><?php
foreach (explode("\n", ler($arquivo)) as $linha) {
    if (preg_match('/^(#{1,6}) (.+)$/', $linha, $titulo)) {
        $nivel = strlen($titulo[1]);
        $slug = preg_replace('/[^\p{L}\p{N}_ -]/u', '', mb_strtolower($titulo[2], 'UTF-8'));
        echo "<h{$nivel} id=\"", escapar(str_replace(' ', '-', $slug)), '">',
            escapar($titulo[2]), "</h{$nivel}>";
        continue;
    }
    if ($doc === 'simulado-aleatorio/README.md'
        && preg_match('~^!\[([^\]]+)\]\((capturas/[a-z0-9-]+\.png)\)$~', $linha, $imagem)) {
        echo '<img loading="lazy" src="simulado-aleatorio/', escapar($imagem[2]),
            '" alt="', escapar($imagem[1]), '">', "\n";
        continue;
    }
    $html = preg_replace_callback('/\[([^\]]+)\]\(([^)\s]+)\)/', static function (array $link) use ($doc): string {
        if (str_starts_with($link[2], 'https://')) {
            $url = $link[2];
        } else {
            [$caminho, $ancora] = array_pad(explode('#', $link[2], 2), 2, '');
            $alvo = realpath(__DIR__ . '/' . dirname($doc) . '/' . $caminho);
            if (!$alvo || !str_starts_with($alvo, __DIR__ . DIRECTORY_SEPARATOR) || !str_ends_with($alvo, '.md')) {
                return $link[1];
            }
            $relativo = str_replace('\\', '/', substr($alvo, strlen(__DIR__) + 1));
            $url = '?doc=' . rawurlencode($relativo) . ($ancora === '' ? '' : '#' . rawurlencode($ancora));
        }
        return '<a href="' . escapar($url) . '">' . $link[1] . '</a>';
    }, escapar($linha));
    echo preg_replace('/\*\*(.+?)\*\*/', '<strong>$1</strong>', $html), "\n";
}
?></main>
</html>
