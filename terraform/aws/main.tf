terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}

variable "aws_region" {
  type    = string
  default = "us-west-2"
}

variable "aws_account_id" {
  type = string
}

variable "lambda_function_name" {
  type = string
}

variable "s3_bucket" {
  type = string
}

variable "api_gateway_id" {
  type = string
}

provider "aws" {
  region              = var.aws_region
  allowed_account_ids = [var.aws_account_id]
}

# Read-only inventory of existing AWS infrastructure.

data "aws_lambda_function" "existing" {
  function_name = var.lambda_function_name
}

data "aws_s3_bucket" "existing" {
  bucket = var.s3_bucket
}

data "aws_apigatewayv2_api" "existing" {
  api_id = var.api_gateway_id
}

output "endpoint" {
  value = data.aws_apigatewayv2_api.existing.api_endpoint
}

output "lambda_name" {
  value = data.aws_lambda_function.existing.function_name
}

output "storage_bucket" {
  value = data.aws_s3_bucket.existing.bucket
}
