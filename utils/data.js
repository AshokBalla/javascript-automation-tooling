function randomEmail(prefix = 'qa-user') {
  return `${prefix}.${Date.now()}@example.test`;
}

module.exports = { randomEmail };
