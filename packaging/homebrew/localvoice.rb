# Homebrew Cask for LocalVoice (macOS Apple Silicon)
#
# After publishing the v1.0.0 GitHub Release, replace `sha256` with the digest
# for `LocalVoice-v1.0.0-macOS-arm64.dmg` from `SHA256SUMS.txt`.
#
# Install locally:
#   brew install --cask ./packaging/homebrew/localvoice.rb

cask "localvoice" do
  arch arm: "arm64"

  version "1.1.0"
  sha256 "REPLACE_WITH_SHA256_FROM_RELEASE_SHA256SUMS_TXT"

  url "https://github.com/Andacbasaran/LocalVoice/releases/download/v#{version}/LocalVoice-v#{version}-macOS-#{arch}.dmg",
      verified: "github.com/Andacbasaran/LocalVoice/"
  name "LocalVoice"
  desc "100% offline, 0 MB VRAM desktop AI text-to-speech reader & audiobook studio"
  homepage "https://localvoice.andacbasaran.com"

  livecheck do
    url :url
    strategy :github_latest
  end

  depends_on arch: :arm64
  depends_on macos: ">= :monterey"

  app "LocalVoice.app"

  zap trash: [
    "~/Library/Application Support/LocalVoice",
    "~/Library/LaunchAgents/com.andacbasaran.localvoice.plist",
    "~/Library/Preferences/com.andacbasaran.localvoice.plist",
    "~/Library/Saved Application State/com.andacbasaran.localvoice.savedState",
  ]
end
