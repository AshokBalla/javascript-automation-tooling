const fs = require('node:fs');

function readJsonFile(path) {
  return JSON.parse(fs.readFileSync(path, 'utf8'));
}

module.exports = { readJsonFile };
