-- TC-Max PostgreSQL Database Setup Script
-- This script runs automatically when the Docker container starts

-- Create extensions that might be useful
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

-- The database 'postgres' and user 'postgres' already exist from the Docker image
-- No additional setup needed for basic functionality
