<?php
declare(strict_types=1);

// O servidor PHP e o menu Python (via PHP CLI) usam o mesmo arquivo e o mesmo bloqueio.
function diretorioDados(): string
{
    $dir = getenv('SIMULADO_DADOS');
    if (!$dir) {
        $home = getenv('HOME') ?: (function_exists('posix_getpwuid')
            ? (posix_getpwuid(posix_geteuid())['dir'] ?? '') : '');
        if (!$home || $home === '/') {
            throw new RuntimeException('Configure SIMULADO_DADOS.');
        }
        $dir = $home . '/.aprendizado/simulado-aleatorio';
    }
    if (!is_dir($dir) && !mkdir($dir, 0700, true) && !is_dir($dir)) {
        throw new RuntimeException('Pasta indisponível.');
    }
    $dir = realpath($dir);
    foreach ([dirname(__DIR__, 2), $_SERVER['DOCUMENT_ROOT'] ?? ''] as $raiz) {
        if ($raiz && str_starts_with($dir . '/', realpath($raiz) . '/')) {
            throw new RuntimeException('Use uma pasta privada fora do site.');
        }
    }
    return $dir;
}

function catalogo(): array
{
    $indice = file_get_contents(dirname(__DIR__) . '/QUESTOES.md');
    $itens = [];
    foreach (preg_split('/^## /m', $indice) as $bloco) {
        if (!preg_match('/^(.+) — \d+ quest(?:ão|ões)/u', $bloco, $m)) continue;
        preg_match_all('/^- \[([A-Z0-9-]+) — .+?\]\(([a-z-]+\/[\w-]+\.md)#.+\)/m', $bloco, $links, PREG_SET_ORDER);
        if (count($links) < 2) continue;
        foreach ($links as [, $id, $arquivo]) $itens[$id] = [$m[1], $arquivo];
    }
    return $itens;
}

function gabarito(string $arquivo, string $id): array
{
    $aula = str_replace("\r", '', file_get_contents(dirname(__DIR__) . '/' . $arquivo));
    if (str_starts_with($id, 'POR-MOR-') && !str_contains($aula, '## Gabarito')) {
        preg_match_all('/\*\*Resposta: ([a-e])\)/', $aula, $letras);
        return [strtoupper($letras[1][(int)substr($id, -3) - 1]), 'ABCD'];
    }
    [$corpo, $fim] = preg_split('/^#{2,3} Gabarito.*$/m', $aula, 2);
    $questoes = preg_split('/^### (?=[A-Z0-9-]+ — )/m', $corpo);
    $respostas = preg_split('/^\d+\. /m', $fim);
    foreach ($questoes as $i => $texto) {
        if (!str_starts_with($texto, "$id — ")) continue;
        if (!isset($respostas[$i])) break;
        preg_match_all('/(?:^|\s)(?:- )?([A-E])\)\s+/', $texto, $opcoes);
        if (!$opcoes[1]) return [null, ''];
        if (preg_match('/^\*\*([A-E])\.\*\*/', $respostas[$i], $m)) {
            return [$m[1], implode('', $opcoes[1])];
        }
    }
    throw new RuntimeException("Revise a aula de $id.");
}

function corrigirRodada(array $dados): array
{
    $itens = catalogo();
    $materias = array_unique(array_column($itens, 0));
    $entrada = $dados['respostas'] ?? null;
    if (!is_array($entrada) || !$entrada || count($entrada) !== count($materias) * 2) {
        throw new InvalidArgumentException();
    }
    $respostas = [];
    $contagem = array_fill_keys($materias, 0);
    foreach ($entrada as $r) {
        $id = $r['id'] ?? null;
        $valor = $r['resposta'] ?? null;
        if (!is_string($id) || !isset($itens[$id]) || isset($respostas[$id]) ||
            !is_string($valor) || trim($valor) === '' || strlen($valor) > 8000) {
            throw new InvalidArgumentException();
        }
        [$materia, $arquivo] = $itens[$id];
        if (++$contagem[$materia] > 2) throw new InvalidArgumentException();
        [$correta, $opcoes] = gabarito($arquivo, $id);
        if ($correta === null) {
            $acerto = $r['autoavaliacao'] ?? null;
            if (!is_bool($acerto)) throw new InvalidArgumentException();
        } else {
            if (strlen($valor) !== 1 || !str_contains($opcoes, $valor)) throw new InvalidArgumentException();
            $acerto = $valor === $correta;
        }
        $respostas[$id] = ['materia' => $materia, 'resposta' => $valor, 'correta' => $correta, 'acerto' => $acerto];
    }
    return ['id' => $dados['rodada'], 'data' => gmdate('c'), 'respostas' => $respostas];
}

function painel(array $pessoas, string $perfil): array
{
    $ranking = [];
    $historico = [];
    foreach ($pessoas as $i => $pessoa) {
        $acertos = $total = 0;
        $meu = $pessoa['perfil'] === $perfil;
        if ($meu) $historico = $pessoa['rodadas'];
        foreach ($pessoa['rodadas'] as $rodada) {
            foreach ($rodada['respostas'] as $r) {
                if ($r['correta'] === null) continue;
                $total++;
                $acertos += (int)$r['acerto'];
            }
        }
        if ($total) $ranking[] = [
            'nome' => $pessoa['nome'], 'numero' => $i + 1, 'meu' => $meu,
            'acertos' => $acertos, 'total' => $total, 'rodadas' => count($pessoa['rodadas']),
        ];
    }
    usort($ranking, static fn($a, $b) =>
        ($b['acertos'] * $a['total'] <=> $a['acertos'] * $b['total'])
        ?: ($b['total'] <=> $a['total']) ?: ($a['numero'] <=> $b['numero']));
    return compact('ranking', 'historico');
}

function executar(array $dados): array
{
    $nome = $dados['nome'] ?? '';
    $token = $dados['token'] ?? '';
    $gravar = isset($dados['rodada']);
    if (!is_string($nome) || ($nome !== '' && !preg_match("/^[\p{L}\p{N} ._'-]{1,32}$/uD", $nome)) ||
        !is_string($token) || !preg_match('/^[a-f0-9]{64}$/D', $token)) {
        throw new InvalidArgumentException();
    }
    $nome = trim(preg_replace('/ +/', ' ', $nome));
    if (($gravar || $nome !== '') && !preg_match('/[\p{L}\p{N}]/u', $nome)) throw new InvalidArgumentException();
    $perfil = $nome === '' ? '' : hash('sha256', $token . strtolower($nome));
    if ($gravar && (!is_string($dados['rodada']) || !preg_match('/^[a-f0-9]{32}$/D', $dados['rodada']))) {
        throw new InvalidArgumentException();
    }
    $dir = diretorioDados();
    $arquivo = "$dir/respostas.json";
    $lock = fopen("$dir/respostas.lock", 'c');
    if (!$lock || !flock($lock, LOCK_EX)) throw new RuntimeException();
    try {
        $fonte = is_file($arquivo) ? $arquivo : __DIR__ . '/respostas.modelo.json';
        $base = json_decode(file_get_contents($fonte), true, 512, JSON_THROW_ON_ERROR);
        if (($base['versao'] ?? null) !== 1 || !is_array($base['participantes'] ?? null)) throw new RuntimeException();
        $pessoas = &$base['participantes'];
        if ($gravar) {
            $i = array_search($perfil, array_column($pessoas, 'perfil'), true);
            if ($i === false) {
                $i = count($pessoas);
                $pessoas[] = ['perfil' => $perfil, 'nome' => $nome, 'rodadas' => []];
            }
            if (!in_array($dados['rodada'], array_column($pessoas[$i]['rodadas'], 'id'), true)) {
                $pessoas[$i]['rodadas'][] = corrigirRodada($dados);
                $json = json_encode($base, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT | JSON_THROW_ON_ERROR);
                $tmp = tempnam($dir, 'rodada-');
                if (!$tmp || file_put_contents($tmp, $json) !== strlen($json) || !rename($tmp, $arquivo)) {
                    if ($tmp) unlink($tmp);
                    throw new RuntimeException();
                }
            }
        }
    } finally {
        fclose($lock);
    }
    return painel($pessoas, $perfil);
}

if (realpath($_SERVER['SCRIPT_FILENAME']) !== __FILE__) return;
ini_set('display_errors', '0');
header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');
try {
    $cli = PHP_SAPI === 'cli';
    if (!$cli && (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST' ||
        explode(';', $_SERVER['CONTENT_TYPE'] ?? '')[0] !== 'application/json')) throw new InvalidArgumentException();
    $texto = file_get_contents($cli ? 'php://stdin' : 'php://input', false, null, 0, 65537);
    $dados = json_decode($texto, true);
    if (strlen($texto) > 65536 || !is_array($dados)) throw new InvalidArgumentException();
    echo json_encode(executar($dados), JSON_UNESCAPED_UNICODE | JSON_THROW_ON_ERROR);
} catch (InvalidArgumentException $e) {
    http_response_code(400);
    echo '{"erro":"Confira o nome e as respostas enviadas."}';
} catch (Throwable $e) {
    error_log($e->getMessage());
    http_response_code(500);
    echo '{"erro":"Histórico indisponível. Verifique a pasta de dados do servidor."}';
}
