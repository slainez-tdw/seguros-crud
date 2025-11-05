#!/bin/bash
# Build Lambda deployment package using Docker
# This works without needing pip installed locally

set -e

echo "🔨 Building Lambda deployment package with Docker..."

# Clean previous builds
rm -rf package/ lambda-package.zip

# Create package directory
mkdir -p package

# Use Docker to install dependencies in a Lambda-compatible environment
docker run --rm -v "$PWD":/var/task public.ecr.aws/lambda/python:3.13 \
    bash -c "pip install -r requirements.txt -t /var/task/package/ --upgrade"

# Copy application code
echo "📦 Copying application code..."
cp -r app package/
cp lambda_function.py package/

# Create deployment zip
echo "🗜️  Creating zip file..."
cd package
zip -r ../lambda-package.zip . -x '*__pycache__*' -x '*.pyc' > /dev/null
cd ..

# Show results
echo "✅ Package created successfully!"
ls -lh lambda-package.zip
echo ""
echo "📦 Deployment package ready: lambda-package.zip"
echo "📊 Package size: $(du -h lambda-package.zip | cut -f1)"
echo ""
echo "To deploy:"
echo "  aws lambda update-function-code --function-name YOUR_FUNCTION --zip-file fileb://lambda-package.zip"
