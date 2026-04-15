import { ApiError, toApiError } from "./errors";


export interface ApiClientOptions {
  baseUrl: string;
}

export interface JsonObject {
  [key: string]: unknown;
}

export class ApiClient {
  private readonly baseUrl: string;

  constructor(options: ApiClientOptions) {
    this.baseUrl = options.baseUrl.replace(/\/$/, "");
  }

  async getJson<T>(path: string): Promise<T> {
    return this.request<T>(path, { method: "GET" });
  }

  async postJson<T>(path: string, body: JsonObject): Promise<T> {
    return this.request<T>(path, {
      method: "POST",
      body: JSON.stringify(body),
    });
  }

  listWorkspaces() {
    return this.getJson<JsonObject>("/workspaces");
  }

  getTask(taskId: string) {
    return this.getJson<JsonObject>(`/tasks/${taskId}`);
  }

  getTaskEvents(taskId: string) {
    return this.getJson<JsonObject>(`/tasks/${taskId}/events`);
  }

  listWikiPages(workspaceId: string) {
    return this.getJson<JsonObject>(`/workspaces/${workspaceId}/wiki-pages`);
  }

  listTools() {
    return this.getJson<JsonObject>("/tools");
  }

  private async request<T>(path: string, init: RequestInit): Promise<T> {
    const response = await fetch(`${this.baseUrl}${path}`, {
      ...init,
      headers: {
        "Content-Type": "application/json",
        ...(init.headers ?? {}),
      },
    });

    if (!response.ok) {
      throw await toApiError(response);
    }

    try {
      return (await response.json()) as T;
    } catch (error) {
      throw new ApiError({
        message: "Expected JSON response but parsing failed.",
        status: response.status,
        details: error,
      });
    }
  }
}
