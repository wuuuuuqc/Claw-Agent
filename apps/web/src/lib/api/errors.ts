export class ApiError extends Error {
  readonly status: number;
  readonly code: string | null;
  readonly details: unknown;
  readonly requestId: string | null;

  constructor(options: {
    message: string;
    status: number;
    code?: string | null;
    details?: unknown;
    requestId?: string | null;
  }) {
    super(options.message);
    this.name = "ApiError";
    this.status = options.status;
    this.code = options.code ?? null;
    this.details = options.details ?? null;
    this.requestId = options.requestId ?? null;
  }
}

export async function toApiError(response: Response): Promise<ApiError> {
  let message = `Request failed with status ${response.status}`;
  let code: string | null = null;
  let details: unknown = null;
  let requestId: string | null = null;

  try {
    const data = (await response.json()) as {
      error?: {
        code?: string;
        message?: string;
        details?: unknown;
        request_id?: string;
      };
    };

    if (data.error?.message) {
      message = data.error.message;
    }

    code = data.error?.code ?? null;
    details = data.error?.details ?? null;
    requestId = data.error?.request_id ?? null;
  } catch {
    // Ignore JSON parsing errors and keep the fallback message.
  }

  return new ApiError({
    message,
    status: response.status,
    code,
    details,
    requestId,
  });
}
