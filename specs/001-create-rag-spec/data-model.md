# Data Model: Integrated RAG Chatbot with Docusaurus Integration

**Date**: 2025-12-10
**Feature**: Integrated RAG Chatbot with Docusaurus Integration
**Branch**: 001-create-rag-spec

## Overview

This document defines the data models for the Integrated RAG Chatbot system, including document storage, chunking strategy, and metadata management. The model is split between a relational store (Neon Postgres) for structured metadata and a vector store (Qdrant) for embeddings.

## Relational Data Model (Neon Postgres)

This model is responsible for storing the canonical information about the documents, chunks, and user interactions.

### 1. `documents` Table

Represents a full document or a large, distinct section of the book from the Docusaurus content.

| Column        | Type      | Constraints      | Description                                |
|---------------|-----------|------------------|--------------------------------------------|
| `id`          | `UUID`    | Primary Key      | Unique identifier for the document.        |
| `title`       | `TEXT`    | Not Null         | Title of the document.                     |
| `source_url`  | `TEXT`    | Not Null, Unique | The URL or unique path to the source file in Docusaurus. |
| `content_hash`| `TEXT`    | Not Null         | A hash (e.g., SHA-256) of the raw content. |
| `metadata`    | `JSONB`   |                  | Additional document-level metadata (author, category, tags, etc.). |
| `created_at`  | `TIMESTAMPTZ` | Not Null   | Timestamp of initial ingestion.            |
| `updated_at`  | `TIMESTAMPTZ` | Not Null   | Timestamp of the last update.              |

### 2. `chunks` Table

Represents a smaller, semantically coherent piece of a document that is suitable for vector embedding.

| Column        | Type      | Constraints      | Description                                |
|---------------|-----------|------------------|--------------------------------------------|
| `id`          | `UUID`    | Primary Key      | Unique identifier for the chunk.           |
| `document_id` | `UUID`    | Foreign Key (documents.id) | Links the chunk to its parent document.    |
| `content`     | `TEXT`    | Not Null         | The actual text content of the chunk.      |
| `chunk_index` | `INTEGER` | Not Null         | The 0-indexed position of the chunk within the document. |
| `token_count` | `INTEGER` | Not Null         | Number of tokens in the chunk.             |
| `created_at`  | `TIMESTAMPTZ` | Not Null   | Timestamp of initial ingestion.            |

### 3. `user_interactions` Table

Tracks user interactions with the chatbot for analytics and improvement.

| Column           | Type         | Constraints      | Description                                |
|------------------|--------------|------------------|--------------------------------------------|
| `id`             | `UUID`       | Primary Key      | Unique identifier for the interaction.     |
| `session_id`     | `TEXT`       | Not Null         | Session identifier to group related interactions. |
| `user_id`        | `TEXT`       |                  | User identifier (if available).            |
| `question`       | `TEXT`       | Not Null         | The user's question.                       |
| `selected_text`  | `TEXT`       |                  | Text selected by the user (if any).        |
| `response`       | `TEXT`       | Not Null         | The chatbot's response.                    |
| `sources`        | `TEXT[]`     |                  | Array of document IDs used in the response.|
| `used_selected_text` | `BOOLEAN`| Not Null         | Whether selected text was used for the answer. |
| `confidence`     | `REAL`       |                  | Confidence score of the response (0.0-1.0).|
| `ip_address`     | `TEXT`       |                  | User's IP address for rate limiting.       |
| `timestamp`      | `TIMESTAMPTZ`| Not Null         | When the interaction occurred.             |

### 4. `api_logs` Table

Logs for API requests for monitoring and debugging purposes.

| Column           | Type         | Constraints      | Description                                |
|------------------|--------------|------------------|--------------------------------------------|
| `id`             | `UUID`       | Primary Key      | Unique identifier for the log entry.       |
| `endpoint`       | `TEXT`       | Not Null         | The API endpoint called.                   |
| `method`         | `TEXT`       | Not Null         | HTTP method (GET, POST, etc.).             |
| `user_id`        | `TEXT`       |                  | User identifier.                           |
| `ip_address`     | `TEXT`       | Not Null         | Client IP address.                         |
| `request_body`   | `JSONB`      |                  | The request payload (excluding sensitive data). |
| `response_status`| `INTEGER`    | Not Null         | HTTP response status code.                 |
| `response_time_ms`| `INTEGER`   | Not Null         | Time taken to process the request.         |
| `error_message`  | `TEXT`       |                  | Error message if request failed.           |
| `timestamp`      | `TIMESTAMPTZ`| Not Null         | When the request was made.                 |

## Vector Data Model (Qdrant)

This model is responsible for storing the vector embeddings and the metadata required for efficient retrieval.

### 1. Vector Point with Payload

Each point in the Qdrant collection corresponds to a chunk from the `chunks` table.

- **Vector**: The high-dimensional OpenAI embedding of the chunk's content.
- **ID**: The UUID of the chunk, matching `chunks.id` in the Postgres database.

### 2. Payload (Vector Metadata)

The payload stored with each vector in Qdrant contains rich metadata for filtering and providing provenance.

| Field          | Type      | Description                                      |
|----------------|-----------|--------------------------------------------------|
| `chunk_id`     | `string`  | The UUID of the chunk.                           |
| `document_id`  | `string`  | The UUID of the parent document.                 |
| `chapter`      | `string`  | The chapter the chunk belongs to (if applicable).|
| `position`     | `integer` | Position of the chunk within the document.       |
| `source_url`   | `string`  | The source URL of the parent document.           |
| `text_snippet` | `string`  | A short (e.g., first 100 chars) snippet of the chunk's content for quick preview. |
| `tags`         | `array`   | Document tags for filtering.                     |
| `embedding_model` | `string` | Model used to generate the embedding (e.g., text-embedding-3-small). |
