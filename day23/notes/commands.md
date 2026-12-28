```bash
aws s3api create-bucket \
  --bucket my-llmops-tfstate \
  --region ap-south-1 \
  --create-bucket-configuration LocationConstraint=ap-south-1

# Versioning (lets you roll back a bad state)
aws s3api put-bucket-versioning \
  --bucket my-llmops-tfstate \
  --versioning-configuration Status=Enabled

# Default encryption
aws s3api put-bucket-encryption \
  --bucket my-llmops-tfstate \
  --server-side-encryption-configuration \
  '{"Rules":[{"ApplyServerSideEncryptionByDefault":{"SSEAlgorithm":"AES256"}}]}'

# Block all public access
aws s3api put-public-access-block \
  --bucket my-llmops-tfstate \
  --public-access-block-configuration \
  BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true

```