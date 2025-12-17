-- Initialize the database for the RAG chatbot application

-- Enable the uuid extension if not already enabled
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- The tables will be created by the application using asyncpg migrations
-- This is just a placeholder for any additional initialization