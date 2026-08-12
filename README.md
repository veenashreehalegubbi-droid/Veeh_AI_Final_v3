# Veeh AI

Veeh AI is a Django-based MCA major-project prototype for vehicle intelligence.

## Included modules
- Sign up / sign in
- First-login OTP verification
- Password reset email flow
- User profile and vehicle/DL fields
- Old-car price prediction using a bundled demo model
- New-car catalogue and announcement notifications
- Demo "new car launched" button
- Vehicle-number lookup with clearly labelled demo data
- Vehicle photo upload / scan interface
- HSRP scan placeholder
- Two-vehicle comparison
- Traffic-fine demo tab with subscription UI
- UPI/card payment UI in demo mode
- Official Parivahan links
- Responsive, clean dashboard UI

## Important production boundaries
This project does NOT pretend to access private government owner/DL records or make real traffic-fine payments.
Government vehicle information requires an authorised integration and user consent. The included lookup is demo data.
Payment is demo-only unless a compliant, RBI-authorised payment provider is configured.
For production, integrate authorised APIs, consent, audit logging, encryption, rate limiting and a real payment gateway.

## Run on Windows
```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Open http://127.0.0.1:8000/

Demo account after seed:
- Username: demo
- Password: Demo@12345

For OTP/password-reset emails in development, messages are printed to the terminal.
To send real email, set:
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=...
EMAIL_PORT=587
EMAIL_HOST_USER=...
EMAIL_HOST_PASSWORD=...
EMAIL_USE_TLS=True

## ML model
The bundled model is generated from a small synthetic training set so the project runs immediately.
Replace it with the user's previous used-car dataset/model by putting the trained artifacts under `ml_artifacts/`.
The predictor supports common fields and falls back safely when an exact feature set is unavailable.


## Real email OTP / password reset
Set these PowerShell environment variables before starting Django:

```powershell
$env:VEEH_SMTP_USER="your-official-gmail@gmail.com"
$env:VEEH_SMTP_APP_PASSWORD="your-16-character-app-password"
$env:VEEH_SMTP_HOST="smtp.gmail.com"
$env:VEEH_SMTP_PORT="587"
$env:VEEH_FROM_EMAIL="Veeh AI <your-official-gmail@gmail.com>"
```

Do NOT use your normal Gmail password. Create a Google App Password for the official account and keep it out of GitHub. With these variables, signup OTP and Django password-reset emails use Gmail SMTP instead of the development console.

## Camera + plate OCR
The browser requests camera permission only after the user taps **Allow camera**. Tesseract.js reads the captured/uploaded plate locally in the browser and puts the detected registration number into the field for verification. OCR is not guaranteed; the user should correct the number before lookup.

## Vehicle-owner data
The project intentionally does not scrape or fabricate private government owner data. The official eChallan/Parivahan portals can require captcha, consent and authorised access. The current lookup is demo data with an explicit official-service link.

## New-car freshness
The seed catalogue is aligned to information available through August 11, 2026, and distinguishes expected August launches from already launched vehicles. Current launch information should be revalidated against manufacturer sources before production use.

## Live comparison research
The comparison screen can construct live Google Search and Google News research links for any two vehicles. For a fully automated research engine, configure Google Programmable Search / Custom Search API credentials and add a server-side source aggregation layer.
