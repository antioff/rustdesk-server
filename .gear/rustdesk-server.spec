Name: rustdesk-server
Version: 1.1.16
# AFALINA: rebuild of the ALT Sisyphus package for p11 (p11 has an older
# version) with system OpenSSL for HTTP (Patch100). See README-AFALINA.md.
Release: alt1.afalina1

Summary: RustDesk Server Program
License: AGPL-3.0
Group: Networking/Other
Url: https://rustdesk.com/
Vcs: https://github.com/rustdesk/rustdesk-server.git

Source: %name-%version.tar
Source1: vendor.tar
Source2: hbb_common.tar
Patch: %name-%version-alt-vendoring-config.patch
Patch1: %name-%version-alt-hbbs-unit-fix.patch
# AFALINA: HTTP client (reqwest) uses system OpenSSL via native-tls on Linux
# too, as upstream already does on Windows and macOS.
Patch100: %name-%version-afalina-native-tls.patch

BuildRequires: rust-cargo
BuildRequires: /proc
BuildRequires: cargo-vendor-checksum
BuildRequires: libssl-devel pkg-config

%description
Self-host your own RustDesk server, it is free and open source.

%prep
%setup -a1 -a2
%autopatch -p1
#move hbb_common files to libs
mv -v hbb_common/* libs/hbb_common

%build
cargo-vendor-checksum --all
cargo build %_smp_mflags --offline --release

%install
install -d %buildroot%_sharedstatedir/%name
install -d %buildroot%_logdir/%name
install -D target/release/hbbr -t %buildroot%_bindir/
install -D target/release/hbbs -t %buildroot%_bindir/
install -D target/release/rustdesk-utils -t %buildroot%_bindir/
install -D systemd/rustdesk-hbbr.service -t %buildroot%_unitdir/
install -D systemd/rustdesk-hbbs.service -t %buildroot%_unitdir/

%check
#has no tests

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
%_sharedstatedir/%name
%_logdir/%name

%changelog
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
