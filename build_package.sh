#!/bin/bash
set -e

echo "🔨 Building Lambda deployment package..."

# Clean previous builds
rm -rf package/ lambda-package.zip

# Create package directory
mkdir -p package

# Note: pip must be installed first
# Run: sudo apt install python3-pip

echo "⚠️  To complete the build, you need to:"
echo "1. Install pip: sudo apt install python3-pip"
echo "2. Install dependencies: pip3 install -r requirements.txt -t package/ --upgrade"
echo "3. Copy application code: cp -r app package/ && cp lambda_function.py package/"
echo "4. Create zip: cd package && zip -r ../lambda-package.zip . -x '*__pycache__*' -x '*.pyc'"
echo ""
echo "Or run these commands manually:"
echo ""
echo "pip3 install -r requirements.txt -t package/ --upgrade"
echo "cp -r app package/"
echo "cp lambda_function.py package/"
echo "cd package && zip -r ../lambda-package.zip . -x '*__pycache__*' -x '*.pyc'"

