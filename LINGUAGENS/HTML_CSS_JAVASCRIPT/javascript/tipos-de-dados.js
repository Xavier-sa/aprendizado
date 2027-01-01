// Execute com Node.js ou cole no console do navegador.
const idade = 16;
const nome = "Ana";
const ativo = true;
const pessoa = { nome, idade };
const frutas = ["maçã", "banana"];
const data = new Date("2022-03-25");

console.log(typeof idade, typeof nome, typeof ativo);
console.log(typeof pessoa, pessoa.nome);
// Arrays e datas também são objetos. Confira o tipo específico de cada um.
console.log(Array.isArray(frutas), data instanceof Date);
