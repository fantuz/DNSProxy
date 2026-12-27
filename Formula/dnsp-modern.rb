class DnspModern < Formula
  desc "DNS-over-HTTPS forwarding proxy with a desktop monitor"
  homepage "https://github.com/fantuz/DNSProxy"
  # Pinned to a published release. scripts/homebrew-pin.py rewrites these three lines.
  url "https://github.com/fantuz/DNSProxy.git",
      tag:      "v4.15.0-modern",
      revision: "1e9ca3c6eaf9fa802c3d294dc5c24c35cf35164e"
  license "MIT"

  depends_on macos: :sequoia

  # The ad-hoc seal of DNSProxy.app covers every byte of the bundle. Nothing in
  # libexec may be rewritten after the build, so Homebrew must leave it alone.
  skip_clean "libexec"

  def install
    # Apple's SDK and system libcurl; no Homebrew library is linked. The script
    # is not executable in Git, and macOS's own bash 3.2 is the shell it targets.
    system "/bin/bash", "scripts/build-macos.sh"

    arch = Hardware::CPU.arm? ? "arm64" : "x86_64"
    build = buildpath/"dist/macos-#{arch}"
    # The service helper installs the resolver beside itself, so they stay together.
    libexec.install build/"dnsp-modern", build/"dnsp-macos", build/"DNSProxy.app"
    bin.install_symlink libexec/"dnsp-modern"
    if native_monitor?
      # Exec the real bundle path so Bundle.main locates its own resolver.
      (bin/"dnsp-gui").write_env_script libexec/"DNSProxy.app/Contents/MacOS/DNSProxy", {}
    else
      # Preserve the launcher of releases pinned before the native monitor.
      (bin/"dnsp-gui").write_env_script libexec/"DNSProxy.app/Contents/Resources/gui/dnsp-gui-macos",
                                        DNSP_GUI_BINARY:         libexec/"dnsp-modern",
                                        PYTHONDONTWRITEBYTECODE: "1"
    end

    system "/usr/bin/codesign", "--verify", "--deep", "--strict", libexec/"DNSProxy.app"
  end

  # The settings of Start-DNSProxy.command: loopback only, an unprivileged port, and
  # loopback metrics for the desktop monitor. It restarts after a crash, not after
  # a refusal to start (a busy port), which would otherwise loop.
  service do
    run [opt_bin/"dnsp-modern", "-l", "127.0.0.1", "-l", "::1", "-p", "5053",
         "--bootstrap-address", "1.1.1.1", "--cache-entries", "256", "-m", "9090"]
    keep_alive crashed: true
    log_path var/"log/dnsp-modern.log"
    error_log_path var/"log/dnsp-modern.log"
  end

  def caveats
    desktop = "The native monitor needs no additional runtime."
    desktop = "This older release needs the GTK runtime: brew install gtk4 pygobject3" unless native_monitor?
    <<~EOS
      Start the resolver in the foreground on loopback, without privileges:
        dnsp-modern -l 127.0.0.1 -p 5053 --bootstrap-address 1.1.1.1
      or keep it running as a background service on 127.0.0.1 and ::1, port 5053,
      with metrics on port 9090. It does not change your Mac's DNS settings:
        brew services start dnsp-modern

      #{desktop}
      Open "#{opt_libexec}/DNSProxy.app" or run:
        dnsp-gui
    EOS
  end

  test do
    expected = version.to_s[/\d+\.\d+\.\d+/]
    assert_match "dnsp-modern #{expected}", shell_output("#{bin}/dnsp-modern --version")

    # Homebrew must have left the signed files exactly as the build wrote them.
    codesign = "/usr/bin/codesign"
    system codesign, "--verify", "--deep", "--strict", libexec/"DNSProxy.app"
    system codesign, "--verify", "--strict", libexec/"dnsp-modern"
    system codesign, "--verify", "--strict", libexec/"dnsp-macos"
    assert_path_exists bin/"dnsp-gui"
    if native_monitor?
      refute_path_exists libexec/"DNSProxy.app/Contents/Resources/gui"
      assert_match "No Homebrew", shell_output("#{bin}/dnsp-gui --help")
    else
      assert_path_exists libexec/"DNSProxy.app/Contents/Resources/gui/dnsp-gui-macos"
    end

    # A header that promises one question but carries none gets FORMERR locally,
    # without any upstream request.
    port = free_port
    pid = spawn bin/"dnsp-modern", "-l", "127.0.0.1", "-p", port.to_s,
                "--bootstrap-address", "1.1.1.1"
    begin
      query = [0x1234, 0x0100, 1, 0, 0, 0].pack("n6")
      reply = nil
      40.times do
        UDPSocket.open do |socket|
          socket.send query, 0, "127.0.0.1", port
          reply, = socket.recvfrom(512) if socket.wait_readable(0.25)
        end
        break if reply
      rescue Errno::ECONNREFUSED
        sleep 0.1
      end
      refute_nil reply, "dnsp-modern did not answer on 127.0.0.1:#{port}"
      assert_equal query[0, 2], reply[0, 2]
      assert_equal 1, reply.getbyte(3) & 0x0f
    ensure
      Process.kill "INT", pid
      Process.wait pid
    end
  end

  private

  def native_monitor?
    Version.new(version.to_s[/\d+\.\d+\.\d+/]) >= "4.16.0"
  end
end
