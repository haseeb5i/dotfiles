#!/bin/sh
# Apply macOS preferences that differ from Apple's defaults. Run by hand: ~/Library/Scripts/macos-defaults.sh
set -eu

# Appearance
defaults write NSGlobalDomain AppleInterfaceStyle -string Dark

# Keyboard and typing
defaults write NSGlobalDomain InitialKeyRepeat -int 25
defaults write NSGlobalDomain KeyRepeat -int 5
defaults write NSGlobalDomain NSAutomaticCapitalizationEnabled -bool false
defaults write NSGlobalDomain NSAutomaticSpellingCorrectionEnabled -bool false
defaults write NSGlobalDomain WebAutomaticSpellingCorrectionEnabled -bool false
defaults write NSGlobalDomain NSSpellCheckerAutomaticallyIdentifiesLanguages -bool false
defaults write NSGlobalDomain NSPreferredSpellServerLanguage -string en_GB

# Trackpad
defaults write NSGlobalDomain com.apple.trackpad.scaling -float 0.875

# Finder
defaults write com.apple.finder FXArrangeGroupViewBy -string Name
defaults write com.apple.finder FXDefaultSearchScope -string SCcf
defaults write com.apple.finder FXEnableExtensionChangeWarning -bool false
defaults write com.apple.finder FXPreferredGroupBy -string Name
defaults write com.apple.finder ShowPathbar -bool true
defaults write com.apple.finder _FXSortFoldersFirst -bool true

# Dock
defaults write com.apple.dock tilesize -int 56
defaults write com.apple.dock magnification -bool true
defaults write com.apple.dock largesize -int 30
defaults write com.apple.dock show-recents -bool false
defaults write com.apple.dock wvous-tl-corner -int 2
defaults write com.apple.dock wvous-tl-modifier -int 0

# Window tiling
defaults write com.apple.WindowManager EnableTiledWindowMargins -bool false
defaults write com.apple.WindowManager HideDesktop -bool true

# Spotlight
defaults write com.apple.Spotlight PasteboardHistoryEnabled -bool false

# Screenshots
mkdir -p "$HOME/Pictures/Screenshots"
defaults write com.apple.screencapture location -string "$HOME/Pictures/Screenshots"

killall Finder Dock SystemUIServer 2>/dev/null || true
echo "Done. Log out and back in for keyboard and trackpad changes."
