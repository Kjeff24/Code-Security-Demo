terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region     = "us-east-1"
  access_key = "AKIAIOSFODNN7EXAMPLE"
  secret_key = "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY"
}

# Public S3 Bucket with no encryption
resource "aws_s3_bucket" "vulnerable_bucket" {
  bucket = "vulnerable-training-bucket"
}

resource "aws_s3_bucket_public_access_block" "vulnerable_bucket_pab" {
  bucket = aws_s3_bucket.vulnerable_bucket.id

  block_public_acls       = false
  block_public_policy     = false
  ignore_public_acls      = false
  restrict_public_buckets = false
}

resource "aws_s3_bucket_policy" "public_read" {
  bucket = aws_s3_bucket.vulnerable_bucket.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect    = "Allow"
        Principal = "*"
        Action    = "s3:*"
        Resource  = "${aws_s3_bucket.vulnerable_bucket.arn}/*"
      }
    ]
  })
}

# Overly permissive security group
resource "aws_security_group" "allow_all" {
  name        = "allow_all_traffic"
  description = "Allow all inbound traffic"

  ingress {
    from_port   = 0
    to_port     = 65535
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  ingress {
    from_port   = 0
    to_port     = 65535
    protocol    = "udp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

# IAM role with excessive permissions
resource "aws_iam_role" "admin_role" {
  name = "vulnerable_admin_role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Principal = {
          Service = "ec2.amazonaws.com"
        }
        Action = "sts:AssumeRole"
      }
    ]
  })
}

resource "aws_iam_role_policy_attachment" "admin_access" {
  role       = aws_iam_role.admin_role.name
  policy_arn = "arn:aws:iam::aws:policy/AdministratorAccess"
}

# Publicly accessible RDS instance without encryption
resource "aws_db_instance" "vulnerable_db" {
  identifier             = "vulnerable-database"
  engine                 = "mysql"
  engine_version         = "8.0"
  instance_class         = "db.t3.micro"
  allocated_storage      = 20
  username               = "admin"
  password               = "Password123!"
  publicly_accessible    = true
  skip_final_snapshot    = true
  storage_encrypted      = false
  vpc_security_group_ids = [aws_security_group.allow_all.id]
}

# EC2 instance with hardcoded credentials in user data
resource "aws_instance" "vulnerable_instance" {
  ami           = "ami-0c55b159cbfafe1f0"
  instance_type = "t2.micro"

  vpc_security_group_ids = [aws_security_group.allow_all.id]
  iam_instance_profile   = aws_iam_instance_profile.vulnerable_profile.name

  user_data = <<-EOF
              #!/bin/bash
              export AWS_ACCESS_KEY_ID=AKIAIOSFODNN7EXAMPLE
              export AWS_SECRET_ACCESS_KEY=wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY
              export DATABASE_PASSWORD=admin123
              export API_KEY=sk-1234567890abcdef
              echo "SECRET_TOKEN=ghp_1234567890abcdefghijklmnopqrstuvwxyz" > /root/.env
              EOF

  tags = {
    Name        = "VulnerableInstance"
    Environment = "production"
    Password    = "admin123"
  }
}

resource "aws_iam_instance_profile" "vulnerable_profile" {
  name = "vulnerable_instance_profile"
  role = aws_iam_role.admin_role.name
}

# IAM user with access keys
resource "aws_iam_user" "vulnerable_user" {
  name = "vulnerable-api-user"
}

resource "aws_iam_user_policy_attachment" "power_user" {
  user       = aws_iam_user.vulnerable_user.name
  policy_arn = "arn:aws:iam::aws:policy/PowerUserAccess"
}

resource "aws_iam_access_key" "user_key" {
  user = aws_iam_user.vulnerable_user.name
}

# Unencrypted EBS volume
resource "aws_ebs_volume" "unencrypted" {
  availability_zone = "us-east-1a"
  size              = 10
  encrypted         = false
}

# Output sensitive information
output "database_password" {
  value     = aws_db_instance.vulnerable_db.password
  sensitive = false
}

output "database_endpoint" {
  value = aws_db_instance.vulnerable_db.endpoint
}

output "access_key_id" {
  value     = aws_iam_access_key.user_key.id
  sensitive = false
}

output "secret_access_key" {
  value     = aws_iam_access_key.user_key.secret
  sensitive = false
}

output "bucket_name" {
  value = aws_s3_bucket.vulnerable_bucket.bucket
}
