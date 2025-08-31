# 🔒 Security Guidelines for OutreachPilot

## 🚨 Critical Security Notice

**NEVER commit API keys, secrets, or sensitive data to version control!**

## 🛡️ Environment Variables Security

### ✅ Secure Configuration

All sensitive data is stored in environment variables and loaded from `.env` file:

```bash
# ✅ CORRECT: All sensitive data in .env file
OPENROUTER_API_KEY=your-actual-api-key-here
RESEND_API_KEY=your-actual-resend-key-here
SECRET_KEY=your-256-bit-secret-key-here
ADMIN_PASS=your-secure-admin-password
```

### ❌ What NOT to Do

```python
# ❌ NEVER hardcode API keys in source code
OPENROUTER_API_KEY = "sk-or-v1-actual-key-here"  # WRONG!
RESEND_API_KEY = "re_actual-key-here"  # WRONG!
```

## 🔧 Configuration Architecture

### Environment Variable Loading

```python
# ✅ CORRECT: Read from environment only
self.openrouter_api_key = os.getenv("OPENROUTER_API_KEY")  # No default!
self.resend_api_key = os.getenv("RESEND_API_KEY")  # No default!
self.secret_key = os.getenv("SECRET_KEY")  # No default!
```

### Validation System

The application validates all required environment variables on startup:

```python
required_vars = [
    ("DATABASE_URL", settings.database_url),
    ("SECRET_KEY", settings.secret_key),
    ("ADMIN_PASS", settings.admin_pass),
    ("OPENROUTER_API_KEY", settings.openrouter_api_key),
    ("FROM_EMAIL", settings.from_email),
    ("PUBLIC_BASE_URL", settings.public_base_url),
]
```

## 📁 File Security

### Protected Files

- `.env` - Contains actual API keys (NEVER commit)
- `.env.local` - Local overrides (NEVER commit)
- `.env.production` - Production secrets (NEVER commit)

### Safe Files

- `.env.example` - Template with placeholder values (safe to commit)
- `config_simple.py` - Reads from environment only (safe to commit)

## 🔑 API Key Management

### Development Setup

1. **Copy template**: `cp .env.example .env`
2. **Add your keys**: Edit `.env` with actual API keys
3. **Never commit**: `.env` is in `.gitignore`

### Production Deployment

1. **Environment Variables**: Set directly in hosting platform
2. **Secret Management**: Use platform-specific secret stores
3. **Key Rotation**: Regularly rotate API keys

## 🛠️ Security Best Practices

### Secret Key Generation

```bash
# Generate secure 256-bit secret key
python -c "import secrets; print(secrets.token_hex(32))"
```

### Admin Password

- Minimum 12 characters
- Include uppercase, lowercase, numbers, symbols
- Use password manager
- Change default password immediately

### API Key Security

- **OpenRouter**: Free tier, but still sensitive
- **Resend**: Rate limited, protect from abuse
- **SendGrid**: Can incur charges, high security priority

## 🚀 Deployment Security

### Vercel

```bash
# Set environment variables in Vercel dashboard
vercel env add OPENROUTER_API_KEY
vercel env add RESEND_API_KEY
vercel env add SECRET_KEY
```

### Render

```yaml
# render.yaml - Use sync: false for secrets
envVars:
  - key: OPENROUTER_API_KEY
    sync: false  # Manual entry required
  - key: SECRET_KEY
    generateValue: true  # Auto-generated
```

### Docker

```bash
# Use environment files (not in git)
docker run --env-file .env.production outreachpilot
```

## 🔍 Security Checklist

### Before Deployment

- [ ] All API keys in environment variables
- [ ] No hardcoded secrets in source code
- [ ] `.env` file in `.gitignore`
- [ ] Strong admin password set
- [ ] Secret key is 256-bit random
- [ ] Environment validation passes

### Regular Maintenance

- [ ] Rotate API keys quarterly
- [ ] Monitor API usage for anomalies
- [ ] Update dependencies regularly
- [ ] Review access logs
- [ ] Backup environment configurations

## 🚨 Incident Response

### If API Key Exposed

1. **Immediately revoke** the exposed key
2. **Generate new key** from provider
3. **Update environment** variables
4. **Monitor usage** for unauthorized access
5. **Review git history** for other exposures

### If Repository Compromised

1. **Rotate all secrets** immediately
2. **Review commit history** for sensitive data
3. **Force push** cleaned history if needed
4. **Notify team members** to update local configs

## 📞 Security Contacts

- **Repository Owner**: [Your GitHub Profile]
- **Security Issues**: Create private GitHub issue
- **Emergency**: [Your Contact Information]

---

**Remember: Security is everyone's responsibility. When in doubt, ask!**
