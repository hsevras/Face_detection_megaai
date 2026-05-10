export const getRoi = (sessionId, limit = 20, offset = 0) =>
  fetch(
    `/api/roi?session_id=${sessionId}&limit=${limit}&offset=${offset}&order=desc`
  ).then((r) => r.json());

export const getSessionStats = (sessionId) =>
  fetch(`/api/roi/session/${sessionId}/stats`).then((r) => r.json());

export const getHealth = () =>
  fetch("/health").then((r) => r.json());
