terraform {
  required_version = ">= 1.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
  
  backend "s3" {
    bucket = "data-platform-terraform-state"
    key    = "infrastructure/terraform.tfstate"
    region = "us-east-1"
  }
}

provider "aws" {
  region = var.aws_region
  
  default_tags {
    tags = {
      Project     = "DataPlatform"
      Environment = var.environment
      ManagedBy   = "Terraform"
    }
  }
}

# Data Lake S3 Buckets
resource "aws_s3_bucket" "data_lake_bronze" {
  bucket = "${var.project_name}-bronze-${var.environment}"
}

resource "aws_s3_bucket" "data_lake_silver" {
  bucket = "${var.project_name}-silver-${var.environment}"
}

resource "aws_s3_bucket" "data_lake_gold" {
  bucket = "${var.project_name}-gold-${var.environment}"
}

# S3 Bucket Encryption
resource "aws_s3_bucket_server_side_encryption_configuration" "data_lake_encryption" {
  for_each = {
    bronze = aws_s3_bucket.data_lake_bronze.id
    silver = aws_s3_bucket.data_lake_silver.id
    gold   = aws_s3_bucket.data_lake_gold.id
  }
  
  bucket = each.value
  
  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

# VPC for Data Platform
resource "aws_vpc" "data_platform_vpc" {
  cidr_block           = "10.0.0.0/16"
  enable_dns_hostnames = true
  enable_dns_support   = true
  
  tags = {
    Name = "${var.project_name}-vpc"
  }
}

# Private Subnets for ECS
resource "aws_subnet" "private_subnets" {
  count             = 2
  vpc_id            = aws_vpc.data_platform_vpc.id
  cidr_block        = "10.0.${count.index + 1}.0/24"
  availability_zone = data.aws_availability_zones.available.names[count.index]
  
  tags = {
    Name = "${var.project_name}-private-subnet-${count.index + 1}"
  }
}

# ECS Cluster for FastAPI
resource "aws_ecs_cluster" "data_platform_cluster" {
  name = "${var.project_name}-cluster"
  
  setting {
    name  = "containerInsights"
    value = "enabled"
  }
}

# RDS Aurora for Metadata
resource "aws_rds_cluster" "metadata_db" {
  cluster_identifier      = "${var.project_name}-metadata-db"
  engine                 = "aurora-postgresql"
  engine_version         = "13.7"
  database_name          = "metadata"
  master_username        = var.db_username
  master_password        = var.db_password
  backup_retention_period = 7
  preferred_backup_window = "07:00-09:00"
  
  vpc_security_group_ids = [aws_security_group.rds_sg.id]
  db_subnet_group_name   = aws_db_subnet_group.metadata_subnet_group.name
  
  storage_encrypted = true
  
  tags = {
    Name = "${var.project_name}-metadata-db"
  }
}

# DynamoDB for Agent Executions
resource "aws_dynamodb_table" "agent_executions" {
  name           = "agent-executions"
  billing_mode   = "PAY_PER_REQUEST"
  hash_key       = "agent_id"
  range_key      = "execution_id"
  
  attribute {
    name = "agent_id"
    type = "S"
  }
  
  attribute {
    name = "execution_id"
    type = "S"
  }
  
  server_side_encryption {
    enabled = true
  }
  
  tags = {
    Name = "${var.project_name}-agent-executions"
  }
}

# Step Functions State Machine
resource "aws_sfn_state_machine" "data_pipeline" {
  name     = "${var.project_name}-pipeline"
  role_arn = aws_iam_role.step_functions_role.arn
  
  definition = file("${path.module}/step_functions.json")
  
  tags = {
    Name = "${var.project_name}-pipeline"
  }
}

# Lambda Functions for Agents
resource "aws_lambda_function" "data_quality_agent" {
  filename         = "data_quality_agent.zip"
  function_name    = "data-quality-agent"
  role            = aws_iam_role.lambda_role.arn
  handler         = "lambda_function.lambda_handler"
  runtime         = "python3.9"
  timeout         = 300
  
  environment {
    variables = {
      DYNAMODB_TABLE = aws_dynamodb_table.agent_executions.name
      S3_BUCKET_GOLD = aws_s3_bucket.data_lake_gold.bucket
    }
  }
  
  tags = {
    Name = "${var.project_name}-data-quality-agent"
  }
}