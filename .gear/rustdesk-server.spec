Name: rustdesk-server
Version: 1.1.16
# AFALINA: rebuild of the ALT Sisyphus package for p11 (p11 has an older
# version) with system OpenSSL for HTTP (Patch100). See README-AFALINA.md.
Release: alt1.afalina3

Summary: RustDesk Server Program
License: AGPL-3.0
Group: Networking/Other
Url: https://rustdesk.com/
Vcs: https://github.com/rustdesk/rustdesk-server.git

Source: %name-%version.tar
Source1: vendor.tar
Source2: hbb_common.tar
# AFALINA: options of the services
Source3: %name.sysconfig
Patch: %name-%version-alt-vendoring-config.patch
Patch1: %name-%version-alt-hbbs-unit-fix.patch
# AFALINA: HTTP client (reqwest) uses system OpenSSL via native-tls on Linux
# too, as upstream already does on Windows and macOS.
Patch100: %name-%version-afalina-native-tls.patch
# AFALINA: system SQLite instead of the copy inside the libsqlite3-sys crate.
Patch101: %name-afalina-system-sqlite.patch
# AFALINA: relay address and key from /etc/sysconfig instead of -r 127.0.0.1
Patch102: %name-afalina-sysconfig.patch

BuildRequires: rust-cargo
BuildRequires: /proc
BuildRequires: cargo-vendor-checksum
BuildRequires: libssl-devel pkg-config
# AFALINA: system libraries instead of the C sources inside the Rust crates
BuildRequires: libsqlite3-devel libsodium-devel libzstd-devel

%description
Self-host your own RustDesk server, it is free and open source.

%prep
%setup -a1 -a2
%autopatch -p1
#move hbb_common files to libs
mv -v hbb_common/* libs/hbb_common

%build
cargo-vendor-checksum --all
# AFALINA: libsodium-sys and zstd-sys take the system library through
# pkg-config (without these variables they build their own static copy)
export SODIUM_USE_PKG_CONFIG=1 ZSTD_SYS_USE_PKG_CONFIG=1
cargo build %_smp_mflags --offline --release

%install
install -d %buildroot%_sharedstatedir/%name
install -d %buildroot%_logdir/%name
install -D target/release/hbbr -t %buildroot%_bindir/
install -D target/release/hbbs -t %buildroot%_bindir/
install -D target/release/rustdesk-utils -t %buildroot%_bindir/
install -D systemd/rustdesk-hbbr.service -t %buildroot%_unitdir/
install -D systemd/rustdesk-hbbs.service -t %buildroot%_unitdir/
install -Dpm 644 %SOURCE3 %buildroot%_sysconfdir/sysconfig/%name

%check
#has no tests
# AFALINA: the server must be linked with the system libraries
for l in libsqlite3 libsodium libssl; do
	readelf -d %buildroot%_bindir/hbbs | grep -q "NEEDED.*$l\.so"
done

%post
%post_service rustdesk-hbbr
%post_service rustdesk-hbbs

%preun
%preun_service rustdesk-hbbr
%preun_service rustdesk-hbbs

%files
%doc README* LICENSE
%_bindir/hbbr
%_bindir/hbbs
%_bindir/rustdesk-utils
%_unitdir/rustdesk-hbbs.service
%_unitdir/rustdesk-hbbr.service
%config(noreplace) %_sysconfdir/sysconfig/%name
%_sharedstatedir/%name
%_logdir/%name

%changelog
* Tue Dec 22 2026 antioff <nobody@altlinux.org> 1.1.16-alt1.afalina3
- Services read /etc/sysconfig/rustdesk-server: relay address, key and
  other options. The relay 127.0.0.1 is no longer sent to the clients.

* Tue Dec 22 2026 antioff <nobody@altlinux.org> 1.1.16-alt1.afalina2
- Use system SQLite, libsodium and zstd instead of the static copies
  built from the Rust crates.

* Fri Dec 18 2026 antioff <nobody@altlinux.org> 1.1.16-alt1.afalina1
- Rebuild of Sisyphus 1.1.16-alt1 for p11 (AfLinux).
- HTTP client uses system OpenSSL (native-tls) instead of rustls.

* Sun Nov 15 2026 Anton Kurachenko <srebrov@altlinux.org> 1.1.16-alt1
- New version 1.1.16.

* Sun May 10 2026 Anton Kurachenko <srebrov@altlinux.org> 1.1.15-alt1
- New version 1.1.15.

* Sun Jan 26 2025 Anton Kurachenko <srebrov@altlinux.org> 1.1.14-alt1
- New version 1.1.14.

* Tue Dec 10 2024 Anton Kurachenko <srebrov@altlinux.org> 1.1.12-alt1
- Initial build for Sisyphus.
