# ECS Deployment Script for SQL Query Buddy
# Region: us-east-2, Account: 919381652897

Write-Host "=== SQL Query Buddy - AWS ECS Deployment ===" -ForegroundColor Cyan

# Variables
$AWS_REGION = "us-east-2"
$AWS_ACCOUNT = "919381652897"
$ECR_REGISTRY = "$AWS_ACCOUNT.dkr.ecr.$AWS_REGION.amazonaws.com"
$APP_REPO = "sql-query-buddy"
$MYSQL_REPO = "sql-query-buddy-mysql"
$CLUSTER_NAME = "sql-query-buddy"
$SERVICE_NAME = "sqlquerybuddy-service-adaohqpt"

Write-Host "`n[1/8] Authenticating with ECR..." -ForegroundColor Yellow
aws ecr get-login-password --region $AWS_REGION | docker login --username AWS --password-stdin $ECR_REGISTRY

Write-Host "`n[2/8] Creating ECR repositories (if they don't exist)..." -ForegroundColor Yellow
aws ecr describe-repositories --repository-names $APP_REPO --region $AWS_REGION 2>$null
if ($LASTEXITCODE -ne 0) {
    aws ecr create-repository --repository-name $APP_REPO --region $AWS_REGION
}

aws ecr describe-repositories --repository-names $MYSQL_REPO --region $AWS_REGION 2>$null
if ($LASTEXITCODE -ne 0) {
    aws ecr create-repository --repository-name $MYSQL_REPO --region $AWS_REGION
}

Write-Host "`n[3/8] Building application Docker image..." -ForegroundColor Yellow
docker build -t $APP_REPO`:latest .

Write-Host "`n[4/8] Building MySQL Docker image with data..." -ForegroundColor Yellow
docker build -f Dockerfile.mysql -t $MYSQL_REPO`:latest .

Write-Host "`n[5/8] Tagging and pushing application image to ECR..." -ForegroundColor Yellow
docker tag $APP_REPO`:latest $ECR_REGISTRY/$APP_REPO`:latest
docker push $ECR_REGISTRY/$APP_REPO`:latest

Write-Host "`n[6/8] Tagging and pushing MySQL image to ECR..." -ForegroundColor Yellow
docker tag $MYSQL_REPO`:latest $ECR_REGISTRY/$MYSQL_REPO`:latest
docker push $ECR_REGISTRY/$MYSQL_REPO`:latest

Write-Host "`n[7/8] Creating secrets in AWS Secrets Manager..." -ForegroundColor Yellow
# NOTE: Replace with your actual secrets
aws secretsmanager create-secret --name sql-query-buddy/openai-key --secret-string "your-openai-api-key-here" --region $AWS_REGION 2>$null
aws secretsmanager create-secret --name sql-query-buddy/mysql-password --secret-string "your-mysql-password-here" --region $AWS_REGION 2>$null

Write-Host "`n[8/8] Attaching IAM policy for Secrets Manager..." -ForegroundColor Yellow
aws iam put-role-policy --role-name ecsTaskExecutionRole --policy-name SecretsManagerAccess --policy-document file://ecs-secrets-policy.json --region $AWS_REGION 2>$null

Write-Host "`n=== Ready to Deploy ===" -ForegroundColor Green
Write-Host "Run these commands to complete deployment:`n"
Write-Host "1. Register task definition:" -ForegroundColor Cyan
Write-Host "   aws ecs register-task-definition --cli-input-json file://task-definition.json --region $AWS_REGION`n"

Write-Host "2. Update ECS service:" -ForegroundColor Cyan
Write-Host "   aws ecs update-service --cluster $CLUSTER_NAME --service $SERVICE_NAME --task-definition sql-query-buddy --force-new-deployment --region $AWS_REGION`n"

Write-Host "3. Monitor deployment:" -ForegroundColor Cyan
Write-Host "   aws ecs describe-services --cluster $CLUSTER_NAME --services $SERVICE_NAME --region $AWS_REGION --query 'services[0].deployments'`n"
