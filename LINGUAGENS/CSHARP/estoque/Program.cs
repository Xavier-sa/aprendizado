using System;
using System.Collections.Generic;

class Produto
{
    public string Nome { get; set; }
    public decimal Preco { get; set; }
    public int Estoque { get; set; }

    public Produto(string nome, decimal preco, int estoque)
    {
        Nome = nome;
        Preco = preco;
        Estoque = estoque;
    }

    public void Vender(int quantidade)
    {
        if (quantidade <= 0)
        {
            Console.WriteLine("A quantidade deve ser positiva.");
            return;
        }

        if (quantidade <= Estoque)
        {
            Estoque -= quantidade;
            Console.WriteLine($"Venda realizada! {quantidade} {Nome}(s) vendido(s).");
        }
        else
        {
            Console.WriteLine($"Não há estoque suficiente para vender {quantidade} {Nome}(s).");
        }
    }

    public void ExibirInformacoes()
    {
        Console.WriteLine($"Produto: {Nome}, Preço: R${Preco}, Estoque: {Estoque} unidades.");
    }
}

class Program
{
    static bool LerDados(out decimal preco, out int estoque)
    {
        estoque = 0;
        Console.Write("Preço do produto: ");
        if (!decimal.TryParse(Console.ReadLine(), out preco) || preco < 0)
        {
            Console.WriteLine("Preço inválido.");
            return false;
        }

        Console.Write("Quantidade em estoque: ");
        if (!int.TryParse(Console.ReadLine(), out estoque) || estoque < 0)
        {
            Console.WriteLine("Estoque inválido.");
            return false;
        }
        return true;
    }

    static void Main(string[] args)
    {
        List<Produto> loja = new List<Produto>();

        // Adicionando alguns produtos
        loja.Add(new Produto("Camiseta", 49.90m, 100));
        loja.Add(new Produto("Calça Jeans", 129.90m, 50));
        loja.Add(new Produto("Tênis", 199.90m, 30));

        bool continuar = true;

        while (continuar)
        {
            Console.WriteLine("Bem-vindo à Loja!");
            Console.WriteLine("1. Cadastrar Produto");
            Console.WriteLine("2. Editar Produto");
            Console.WriteLine("3. Realizar Venda");
            Console.WriteLine("4. Exibir Produtos");
            Console.WriteLine("5. Sair");
            Console.Write("Escolha uma opção: ");
            string opcao = Console.ReadLine();

            switch (opcao)
            {
                case "1":
                    // Cadastrar produto
                    Console.Write("Digite o nome do produto: ");
                    string nomeProduto = Console.ReadLine();
                    if (string.IsNullOrWhiteSpace(nomeProduto))
                    {
                        Console.WriteLine("Informe o nome do produto.");
                        break;
                    }
                    decimal precoProduto;
                    int estoqueProduto;
                    if (!LerDados(out precoProduto, out estoqueProduto)) break;

                    Produto novoProduto = new Produto(nomeProduto, precoProduto, estoqueProduto);
                    loja.Add(novoProduto);
                    Console.WriteLine($"Produto {nomeProduto} cadastrado com sucesso!");
                    break;

                case "2":
                    // Editar produto
                    Console.Write("Digite o nome do produto que deseja editar: ");
                    string nomeParaEditar = Console.ReadLine();
                    Produto produtoEditar = loja.Find(p => string.Equals(p.Nome, nomeParaEditar, StringComparison.OrdinalIgnoreCase));

                    if (produtoEditar != null)
                    {
                        decimal novoPreco;
                        int novoEstoque;
                        if (!LerDados(out novoPreco, out novoEstoque)) break;
                        produtoEditar.Preco = novoPreco;
                        produtoEditar.Estoque = novoEstoque;
                        Console.WriteLine("Produto atualizado com sucesso!");
                    }
                    else
                    {
                        Console.WriteLine("Produto não encontrado!");
                    }
                    break;

                case "3":
                    // Realizar venda
                    Console.Write("Digite o nome do produto para venda: ");
                    string nomeVenda = Console.ReadLine();
                    Produto produtoVenda = loja.Find(p => string.Equals(p.Nome, nomeVenda, StringComparison.OrdinalIgnoreCase));

                    if (produtoVenda != null)
                    {
                        Console.Write("Digite a quantidade a ser vendida: ");
                        int quantidadeVenda;
                        if (!int.TryParse(Console.ReadLine(), out quantidadeVenda))
                        {
                            Console.WriteLine("Informe uma quantidade inteira.");
                            break;
                        }
                        produtoVenda.Vender(quantidadeVenda);
                    }
                    else
                    {
                        Console.WriteLine("Produto não encontrado!");
                    }
                    break;

                case "4":
                    // Exibir produtos
                    Console.WriteLine("\nProdutos disponíveis na loja:");
                    foreach (var produto in loja)
                    {
                        produto.ExibirInformacoes();
                    }
                    break;

                case null:
                case "5":
                    // Sair
                    continuar = false;
                    break;

                default:
                    Console.WriteLine("Opção inválida! Tente novamente.");
                    break;
            }
        }
    }
}
