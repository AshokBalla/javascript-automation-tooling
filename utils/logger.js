function buildLogger(scope) {
  return {
    info(message, meta = {}) {
      return `[${scope}] ${message} ${JSON.stringify(meta)}`.trim();
    },
  };
}

module.exports = { buildLogger };
