"use strict";

// The only copy of the chalkboard lines. Design and launch quote these words.
const bake = {
  today: [
    { name: "Sourdough", out: "7" },
    { name: "Rye", out: "9" },
  ],
  saturday: "Pre-order by Thursday for Saturday.",
};

function boardLines(data) {
  return [
    ...data.today.map((row) => `${row.name} out at ${row.out}.`),
    data.saturday,
  ];
}

module.exports = { bake, boardLines };
