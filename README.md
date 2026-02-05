# Vulnerable Flask Application - Security Training

⚠️ **WARNING: This application is INTENTIONALLY VULNERABLE and should ONLY be used for security training, demonstrations, and testing security tools in isolated environments. NEVER deploy this to production or expose it to the internet.**

## Purpose

This application demonstrates common security vulnerabilities for educational purposes:

### Application Vulnerabilities

1. **SQL Injection** - `/search` endpoint with unsanitized input
2. **Cross-Site Scripting (XSS)** - `/comment` endpoint renders unescaped user input
3. **Insecure Direct Object References (IDOR)** - `/user` endpoint allows access to any user ID
4. **Command Injection** - `/ping` endpoint executes shell commands
5. **Weak Authentication** - Simple username/password with no security
6. **Hardcoded Credentials** - AWS keys, passwords in source code
7. **Insecure File Uploads** - No validation on uploaded files
8. **Information Disclosure** - `/config` endpoint exposes sensitive data
9. **Unvalidated Redirects** - `/redirect` endpoint allows open redirects
10. **Plaintext Password Storage** - Passwords stored without hashing

### AWS/Infrastructure Vulnerabilities

1. **Hardcoded AWS Credentials** - In multiple files
2. **Public S3 Buckets** - Buckets with public read/write access
3. **Overly Permissive IAM Policies** - Admin and wildcard permissions
4. **Publicly Accessible Databases** - RDS instances exposed to internet
5. **Unencrypted Data Storage** - No encryption on S3, RDS, EBS
6. **Insecure Security Groups** - All ports open to 0.0.0.0/0
7. **Exposed Sensitive Information in User Data** - Credentials in EC2 user data
8. **Misconfigured CloudFormation Templates** - Security issues in IaC
9. **Insecure Terraform Configurations** - Hardcoded credentials, public resources
10. **Excessive Permissions** - IAM roles with unnecessary access

## Files

- `app.py` - Vulnerable Flask application
- `cloudformation.yaml` - Vulnerable CloudFormation template
- `main.tf` - Vulnerable Terraform configuration
- `aws_config.py` - Python script with hardcoded AWS credentials
- `.env` - Exposed environment variables
- `overly-permissive-policy.json` - Insecure IAM policy
- `requirements.txt` - Python dependencies

## Setup

```bash
# Install dependencies
pip install -r requirements.txt

# Run the application
python app.py
```

The application will run on `http://0.0.0.0:5000`

## Testing Vulnerabilities

### SQL Injection
```
http://localhost:5000/search?q=' OR '1'='1
```

### XSS
```
POST to /comment with: <script>alert('XSS')</script>
```

### Command Injection
```
http://localhost:5000/ping?host=localhost; cat /etc/passwd
```

### IDOR
```
http://localhost:5000/user?id=2
```

## Security Scanning

Use tools like:
- **SAST**: Bandit, Semgrep, SonarQube
- **DAST**: OWASP ZAP, Burp Suite
- **IaC Scanning**: Checkov, tfsec, cfn-nag
- **Secret Scanning**: TruffleHog, GitLeaks, AWS Secrets Manager

## Disclaimer

This code is for EDUCATIONAL PURPOSES ONLY. The vulnerabilities are intentional and should never be replicated in production systems. Always follow security best practices in real applications.
