// The backend answers every error as {"error": {"code", "message"}} (structure.md, API conventions).
export class ApiError extends Error {
  readonly status: number;
  readonly code: string;

  constructor(status: number, code: string, message: string) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
    this.code = code;
  }

  /**
   * A retry button makes sense when repeating the request can help: 503 (Movie Data Provider
   * unavailable), 502 and 504 (nginx, while the backend is down or restarting), and an unreachable server.
   */
  get canRetry(): boolean {
    return [502, 503, 504].includes(this.status) || this.code === 'NETWORK_ERROR';
  }
}
