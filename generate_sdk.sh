#!/bin/bash

echo "Generating Python SDK from OpenAPI specification..."

# Check if server is running
echo "Checking if server is running..."
if ! curl -s http://localhost:8000/health > /dev/null; then
    echo "Server is not running!"
    echo "Please start the server first with './run.sh'"
    echo "The server should be available at http://localhost:8000"
    exit 1
fi

# Check if Java is installed
if ! command -v java &> /dev/null; then
    echo "Java is required but not found in PATH"
    echo "Please install Java to use OpenAPI Generator CLI"
    exit 1
fi

# Download OpenAPI Generator CLI if not exists
if [ ! -f "openapi-generator-cli.jar" ]; then
    echo "Downloading OpenAPI Generator CLI..."
    curl -o openapi-generator-cli.jar https://repo1.maven.org/maven2/org/openapitools/openapi-generator-cli/7.0.1/openapi-generator-cli-7.0.1.jar
fi

# Remove existing SDK directory
if [ -d "google_quiz_sdk" ]; then
    echo "Removing existing SDK directory..."
    rm -rf google_quiz_sdk
fi

echo "Generating Python SDK..."
java -jar openapi-generator-cli.jar generate \
    -i http://localhost:8000/openapi.json \
    -g python \
    -o google_quiz_sdk \
    --package-name google_quiz_sdk \
    --additional-properties=packageVersion=1.0.0,projectName=google-quiz-sdk

if [ $? -ne 0 ]; then
    echo "Failed to generate SDK"
    exit 1
fi

echo
echo "SDK generated successfully in 'google_quiz_sdk' directory!"
echo
echo "To install the SDK:"
echo "  cd google_quiz_sdk"
echo "  pip install ."
echo
echo "To use the SDK:"
echo "  from google_quiz_sdk import ApiClient, Configuration, QuizzesApi"
echo