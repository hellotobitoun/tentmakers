"use strict";

const assert = require("node:assert");
const { bake, boardLines } = require("./bake.js");

const lines = boardLines(bake);

assert.equal(lines[0], "Sourdough out at 7.");
assert.equal(lines[1], "Rye out at 9.");
assert.equal(lines[2], "Pre-order by Thursday for Saturday.");
assert.equal(lines.length, 3);

console.log(lines.join("\n"));
