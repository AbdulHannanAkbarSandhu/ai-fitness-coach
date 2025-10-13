#!/bin/bash

cd ~/Desktop/ai-fitness-coach

BUCKET_NAME=$(cat bucket_name.txt)

echo "Uploading to bucket: $BUCKET_NAME"
echo ""

# Upload all files to S3
aws s3 sync frontend/build/ s3://$BUCKET_NAME/ \
  --delete \
  --cache-control max-age=31536000 \
  --exclude index.html

# Upload index.html separately (no cache)
aws s3 cp frontend/build/index.html s3://$BUCKET_NAME/ \
  --cache-control max-age=0,no-cache,no-store,must-revalidate

echo ""
echo "✅ Frontend deployed!"
echo ""
echo "🌐 Your app is live at:"
echo "http://$BUCKET_NAME.s3-website-us-east-1.amazonaws.com"
echo ""
