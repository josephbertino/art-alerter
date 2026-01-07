#!/bin/bash
# Setup script for fcron on macOS

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

echo "Setting up fcron for Art Alerter..."

# Check if fcron is installed
if ! command -v fcron &> /dev/null; then
    echo "Fcron is not installed. Installing via Homebrew..."
    if ! command -v brew &> /dev/null; then
        echo "Error: Homebrew is not installed. Please install Homebrew first:"
        echo "  /bin/bash -c \"\$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)\""
        exit 1
    fi
    
    # Try to install fcron via Homebrew
    if brew install fcron 2>/dev/null; then
        echo "Fcron installed successfully via Homebrew."
    else
        echo "Fcron is not available via Homebrew. Trying MacPorts..."
        if command -v port &> /dev/null; then
            echo "Installing fcron via MacPorts..."
            sudo port install fcron
        else
            echo "Error: Neither Homebrew nor MacPorts found."
            echo "Please install Homebrew or MacPorts first."
            echo ""
            echo "For Homebrew:"
            echo "  /bin/bash -c \"\$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)\""
            echo ""
            echo "For MacPorts:"
            echo "  Visit: https://www.macports.org/install.php"
            exit 1
        fi
    fi
fi

# Make wrapper script executable
chmod +x "$SCRIPT_DIR/run_art_alerter.sh"

# Find fcron location
FCRON_BIN=$(which fcron)
FCRON_DIR=$(dirname "$FCRON_BIN")
FCRON_ETC_DIR=""

# Determine fcron configuration directory based on installation method
if [[ "$FCRON_BIN" == *"/opt/homebrew"* ]] || [[ "$FCRON_BIN" == *"/usr/local"* ]]; then
    # Homebrew installation
    FCRON_ETC_DIR="/usr/local/etc"  # or /opt/homebrew/etc for Apple Silicon
    if [ -d "/opt/homebrew/etc" ]; then
        FCRON_ETC_DIR="/opt/homebrew/etc"
    fi
elif [[ "$FCRON_BIN" == *"/opt/local"* ]]; then
    # MacPorts installation
    FCRON_ETC_DIR="/opt/local/etc"
else
    FCRON_ETC_DIR="/etc"
fi

echo ""
echo "Fcron found at: $FCRON_BIN"
echo "Configuration directory: $FCRON_ETC_DIR"
echo ""

# Create fcron configuration if it doesn't exist
if [ ! -f "$FCRON_ETC_DIR/fcron.conf" ]; then
    echo "Creating fcron configuration file..."
    if [ -f "$FCRON_ETC_DIR/fcron.conf.sample" ]; then
        sudo cp "$FCRON_ETC_DIR/fcron.conf.sample" "$FCRON_ETC_DIR/fcron.conf"
    else
        # Create a basic fcron.conf
        sudo tee "$FCRON_ETC_DIR/fcron.conf" > /dev/null <<EOF
# Fcron configuration file
# See fcron.conf(5) for details

# Allow users to use fcron
allow_users = *

# Spool directory
spool_dir = /var/spool/fcron

# Log file
log_file = /var/log/fcron.log
EOF
    fi
fi

# Create spool directory
echo "Creating fcron spool directory..."
sudo mkdir -p /var/spool/fcron
sudo chown root:wheel /var/spool/fcron
sudo chmod 700 /var/spool/fcron

# Start fcron daemon
echo "Starting fcron daemon..."
if [ -f "/Library/LaunchDaemons/org.macports.fcron.plist" ]; then
    # MacPorts
    sudo launchctl load -w /Library/LaunchDaemons/org.macports.fcron.plist 2>/dev/null
elif [ -f "/opt/homebrew/opt/fcron/homebrew.mxcl.fcron.plist" ]; then
    # Homebrew (Apple Silicon)
    sudo cp /opt/homebrew/opt/fcron/homebrew.mxcl.fcron.plist /Library/LaunchDaemons/
    sudo launchctl load -w /Library/LaunchDaemons/homebrew.mxcl.fcron.plist
elif [ -f "/usr/local/opt/fcron/homebrew.mxcl.fcron.plist" ]; then
    # Homebrew (Intel)
    sudo cp /usr/local/opt/fcron/homebrew.mxcl.fcron.plist /Library/LaunchDaemons/
    sudo launchctl load -w /Library/LaunchDaemons/homebrew.mxcl.fcron.plist
else
    echo "Warning: Could not find fcron launchd plist. You may need to start fcron manually."
    echo "Try: sudo fcron -f"
fi

echo ""
echo "✅ Fcron setup complete!"
echo ""
echo "Now you need to add your job to fcron:"
echo ""
echo "1. Edit your fcrontab:"
echo "   fcrontab -e"
echo ""
echo "2. Add this line with your desired schedule (example: every 14 days):"
echo "   @ 14d $SCRIPT_DIR/run_art_alerter.sh"
echo "   (Change '14d' to your desired interval, e.g., '7d' for weekly, '30d' for monthly)"
echo ""
echo "3. Save and exit the editor"
echo ""
echo "4. Verify your job is scheduled:"
echo "   fcrontab -l"
echo ""
echo "The art alerter will now run on your configured schedule, even if your computer was off!"

