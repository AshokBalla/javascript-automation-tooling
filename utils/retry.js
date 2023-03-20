async function retry(task, options = {}) {
  const attempts = options.attempts ?? 3;
  const intervalMs = options.intervalMs ?? 10;
  let lastError;
  for (let index = 0; index < attempts; index += 1) {
    try {
      return await task(index + 1);
    } catch (error) {
      lastError = error;
      if (index + 1 < attempts) {
        await new Promise((resolve) => setTimeout(resolve, intervalMs));
      }
    }
  }
  throw lastError;
}

module.exports = { retry };
