# Art Alerter 🎨

An AI agent that searches for current and upcoming art exhibitions for your favorite artists and sends you periodic email digests.

## Features

- Reads artist names from a CSV file
- Searches the web for current and upcoming exhibitions in North America (USA, Canada, Mexico)
- Sends beautifully formatted email digests with all exhibition details
- Runs automatically on a configurable schedule using fcron (catches up if computer was off)

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Email and Anthropic Claude API

1. **Create a Gmail App Password:**
   - Go to your Google Account settings
   - Enable 2-Step Verification if not already enabled
   - Go to "App passwords" and generate a new app password for "Mail"
   - Copy the 16-character password

2. **Set up Anthropic Claude API:**
   
   a. **Create an Anthropic account:**
      - Go to [Anthropic Console](https://console.anthropic.com/)
      - Sign up or log in
   
   b. **Get your API key:**
      - Go to "API Keys" in the console
      - Click "Create Key"
      - Give it a name (e.g., "Art Alerter")
      - Copy the API key (you won't be able to see it again, so save it securely)

3. **Create `config.json` from the example:**
   ```bash
   cp config.json.example config.json
   ```

4. **Edit `config.json` with your credentials:**
   ```json
   {
     "email": "your-email@gmail.com",
     "app_password": "your-16-character-app-password",
     "anthropic_api_key": "your-anthropic-api-key"
   }
   ```

**Note:** Anthropic Claude API is pay-per-use. Check [Anthropic's pricing](https://www.anthropic.com/pricing) for current rates. The script uses Claude 3.5 Sonnet for intelligent exhibition search and extraction.

### 3. Add Your Artists

Edit `artists.csv` and add one artist name per line

### 4. Test the Script

Run the script manually to test:
```bash
python3 art_alerter.py
```

### 5. Set Up Scheduling with Fcron (macOS)

Fcron ensures your script runs on schedule, even if your computer was off during scheduled times. It will catch up and run the job when your Mac is powered on.

**Quick Setup (Recommended):**

Simply run the setup script:
```bash
./setup_fcron.sh
```

This will:
- Install fcron via Homebrew or MacPorts (if not already installed)
- Create necessary directories and configuration
- Start the fcron daemon
- Guide you through adding your job

**After running the setup script, add your job:**

1. **Edit your fcrontab:**
   ```bash
   fcrontab -e
   ```

2. **Add this line with your desired schedule:**
   ```
   @ 14d /Users/josephbertino/Library/CloudStorage/Dropbox/Coding/art-alerter/run_art_alerter.sh
   ```
   (Update the path to match your actual script location. Change `14d` to your desired interval, e.g., `7d` for weekly, `30d` for monthly)

3. **Save and exit the editor**

4. **Verify your job is scheduled:**
   ```bash
   fcrontab -l
   ```

**Manual Setup:**

If you prefer to set up manually:

1. **Install Fcron:**
   ```bash
   # Via Homebrew (if available)
   brew install fcron
   
   # Or via MacPorts
   sudo port install fcron
   ```

2. **Make wrapper script executable:**
   ```bash
   chmod +x run_art_alerter.sh
   ```

3. **Start fcron daemon** (the setup script handles this, but if doing manually):
   ```bash
   # For MacPorts
   sudo launchctl load -w /Library/LaunchDaemons/org.macports.fcron.plist
   
   # For Homebrew, check the installation directory for the plist file
   ```

4. **Add your job to fcrontab:**
   ```bash
   fcrontab -e
   # Add: @ 14d /path/to/run_art_alerter.sh
   # (Change 14d to your desired interval)
   ```

**How Fcron Works:**
- Fcron is a cron-like daemon that handles jobs that may have been missed
- The `@ 14d` syntax means "run every 14 days" (you can change this to any interval, e.g., `7d` for weekly, `30d` for monthly)
- If your computer was off, fcron will catch up and run the job when it next starts
- Perfect for laptops that may be off during scheduled times
- No need to track last run dates manually - fcron handles it automatically!

**Verify it's working:**
```bash
# Check if fcron is running
ps aux | grep fcron

# List your scheduled jobs
fcrontab -l

# Check fcron logs
tail -f /var/log/fcron.log
```


## File Structure

- `art_alerter.py` - Main script that searches and sends emails
- `run_art_alerter.sh` - Simple wrapper script that runs the Python script
- `artists.csv` - List of artists to search for
- `config.json` - Email configuration (create from config.json.example)
- `setup_fcron.sh` - Automated setup script for fcron
- `art_alerter.log` - Log file (created automatically)

## How It Works

1. Reads artist names from `artists.csv`
2. For each artist, uses Anthropic Claude AI to intelligently search for exhibitions
3. Claude searches the web, filters for North American venues (USA, Canada, Mexico), and extracts structured exhibition details
4. Compiles all findings into an email digest
5. Sends the email via Gmail SMTP

## Troubleshooting

- **Email not sending**: Check that your Gmail app password is correct and 2-Step Verification is enabled
- **Anthropic API errors**: 
  - Verify your API key is correct in `config.json`
  - Check that you have sufficient API credits in your Anthropic account
  - Ensure your API key has the necessary permissions
  - Check the logs for specific error messages
- **No exhibitions found**: Try running manually to see log output. The search may need refinement for specific artists
- **Scheduled job not running**: 
  - Check fcron is running: `ps aux | grep fcron`
  - Verify your job is scheduled: `fcrontab -l`
  - Check fcron logs: `tail -f /var/log/fcron.log`
  - Check art alerter logs: `tail -f art_alerter.log`

## License

MIT

