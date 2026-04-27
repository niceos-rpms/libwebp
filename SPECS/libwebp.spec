%global _hardened_build 1

%bcond_with java
%bcond_with mingw

Name:           libwebp
Version:        1.6.0
Release:        1%{?dist}
Summary:        Library and tools for the WebP graphics format
Summary(ru):    Библиотека и утилиты для графического формата WebP
# RU: Базовая лицензия — BSD-3-Clause; дополнительный патентный грант — в файле PATENTS.
# EN: Base license is BSD-3-Clause; an additional patent grant is provided in the PATENTS file.
License:        BSD-3-Clause WITH AdditionRef-WebM-patent-license
URL:            http://webmproject.org/
Source0:        http://downloads.webmproject.org/releases/webp/%{name}-%{version}.tar.gz
Source1:        libwebp_jni_example.java
Patch1:         https://src.fedoraproject.org/rpms/libwebp/raw/rawhide/f/libwebp-mingw-libsuffix.patch
Patch2:         https://src.fedoraproject.org/rpms/libwebp/raw/rawhide/f/libwebp-cmakedir.patch
Patch3:         https://src.fedoraproject.org/rpms/libwebp/raw/rawhide/f/libwebp-rpath.patch

Packager:       NICE SOFT GROUP LLC (ООО "НАЙС СОФТ ГРУПП") 5024245440 <niceos@ncsgp.ru>
Vendor:         NiceSOFT
Distribution:   NiceOS.Core
BugURL:         https://bugs.niceos.ru/
VCS:            https://specs.niceos.ru/rmps/%{name}

BuildRequires:  cmake
BuildRequires:  gcc
BuildRequires:  giflib-devel
BuildRequires:  libjpeg-devel
BuildRequires:  libpng-devel

%if %{with java}
BuildRequires:  java-devel
BuildRequires:  swig
%endif

%if %{with mingw}
BuildRequires:  mingw32-binutils
BuildRequires:  mingw32-filesystem >= 95
BuildRequires:  mingw32-gcc
BuildRequires:  mingw32-giflib
BuildRequires:  mingw32-libjpeg
BuildRequires:  mingw32-libpng

BuildRequires:  mingw64-binutils
BuildRequires:  mingw64-filesystem >= 95
BuildRequires:  mingw64-gcc
BuildRequires:  mingw64-giflib
BuildRequires:  mingw64-libjpeg
BuildRequires:  mingw64-libpng
%endif

%description
WebP is an image format that does lossy compression of digital
photographic images. WebP consists of a codec based on VP8, and a
container based on RIFF. Webmasters, web developers and browser
developers can use WebP to compress, archive and distribute digital
images more efficiently.

%description -l ru
WebP — формат изображений с потерями для цифровых фотографий. Он состоит
из кодека на базе VP8 и контейнера на базе RIFF. WebP позволяет
эффективнее сжимать, архивировать и распространять цифровые изображения.

%package        tools
Summary:        The WebP command line tools
Summary(ru):    Утилиты командной строки WebP
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description -n %{name}-tools
WebP command line tools for encoding, decoding, inspecting, and muxing images
in the WebP format.

%description -l ru -n %{name}-tools
Утилиты командной строки для кодирования, декодирования, анализа и
мультиплексирования изображений в формате WebP.

%package        devel
Summary:        Development files for libwebp
Summary(ru):    Файлы разработки для libwebp
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description -n %{name}-devel
Header files and development libraries for building applications that use
libwebp and related components.

%description -l ru -n %{name}-devel
Пакет %{name}-devel содержит заголовочные файлы и файлы разработки,
необходимые для сборки приложений, использующих библиотеки WebP.

%if %{with java}
%package        java
Summary:        Java bindings for libwebp
Summary(ru):    Java-привязки для libwebp
Requires:       %{name}%{?_isa} = %{version}-%{release}
Requires:       java-headless

%description -n %{name}-java
Java bindings for libwebp.

%description -l ru -n %{name}-java
Java-привязки для libwebp.
%endif

%if %{with mingw}
%package -n mingw32-%{name}
Summary:        MinGW Windows %{name} library
Summary(ru):    Windows-библиотека %{name} для MinGW
BuildArch:      noarch

%description -n mingw32-%{name}
MinGW Windows %{name} library.

%description -l ru -n mingw32-%{name}
Windows-библиотека %{name}, собранная для MinGW.

%package -n mingw64-%{name}
Summary:        MinGW Windows %{name} library
Summary(ru):    Windows-библиотека %{name} для MinGW
BuildArch:      noarch

%description -n mingw64-%{name}
MinGW Windows %{name} library.

%description -l ru -n mingw64-%{name}
Windows-библиотека %{name}, собранная для MinGW.
%endif

%prep
%autosetup -p1

%build
# RU: Нативная сборка.
# EN: Native build.
%cmake
%cmake_build

%if %{with mingw}
# RU: Сборка MinGW.
# EN: MinGW build.
%mingw_cmake -DWEBP_BUILD_VWEBP=OFF
%mingw_make_build
%endif

%if %{with java}
# RU: Java-привязки, сгенерированные SWIG.
# EN: Java bindings generated with SWIG.
cp -p %{SOURCE1} .
pushd swig
rm -rf libwebp.jar libwebp_java_wrap.c java
mkdir -p java/com/google/webp
swig -ignoremissing -I../src -java \
    -package com.google.webp \
    -outdir java/com/google/webp \
    -o libwebp_java_wrap.c libwebp.swig

gcc %{build_cflags} %{build_ldflags} -shared \
    -I/usr/lib/jvm/java/include \
    -I/usr/lib/jvm/java/include/linux \
    -I../src \
    -L../%{_vpath_builddir} -lwebp libwebp_java_wrap.c \
    -o libwebp_jni.so

pushd java
javac com/google/webp/libwebp.java
jar cf ../libwebp.jar com/google/webp/*.class
popd
popd
%endif

%install
# RU: Нативная установка.
# EN: Native install.
%cmake_install

%if %{with mingw}
# RU: Установка MinGW.
# EN: MinGW install.
%mingw_make_install

# RU: Удаляем man-страницы из MinGW-пакетов.
# EN: Remove man pages from MinGW subpackages.
rm -rf %{buildroot}%{mingw32_mandir}
rm -rf %{buildroot}%{mingw64_mandir}
%endif

# RU: Удаляем *.la.
# EN: Remove *.la.
find %{buildroot}%{_libdir} -type f -name '*.la' -delete

%if %{with java}
# RU: Устанавливаем Java-привязки.
# EN: Install Java bindings.
install -d %{buildroot}%{_libdir}/%{name}-java
install -pm 0644 swig/*.jar %{buildroot}%{_libdir}/%{name}-java/
install -pm 0755 swig/*.so  %{buildroot}%{_libdir}/%{name}-java/
%endif

%check
%ctest

%ldconfig_scriptlets

%files
%doc README.md PATENTS NEWS AUTHORS
%license COPYING
%{_libdir}/%{name}.so.7*
%{_libdir}/%{name}decoder.so.3*
%{_libdir}/%{name}demux.so.2*
%{_libdir}/%{name}mux.so.3*
%{_libdir}/libsharpyuv.so.0*

%files devel
%{_libdir}/%{name}.so
%{_libdir}/%{name}decoder.so
%{_libdir}/%{name}demux.so
%{_libdir}/%{name}mux.so
%{_libdir}/libsharpyuv.so
%{_includedir}/webp/
%{_libdir}/pkgconfig/libwebp.pc
%{_libdir}/pkgconfig/libwebpdecoder.pc
%{_libdir}/pkgconfig/libwebpdemux.pc
%{_libdir}/pkgconfig/libwebpmux.pc
%{_libdir}/pkgconfig/libsharpyuv.pc
%{_libdir}/cmake/WebP/

%files tools
%{_bindir}/cwebp
%{_bindir}/dwebp
%{_bindir}/gif2webp
%{_bindir}/img2webp
%{_bindir}/webpinfo
%{_bindir}/webpmux
%{_mandir}/man*/*

%if %{with java}
%files java
%doc libwebp_jni_example.java
%{_libdir}/%{name}-java/
%endif

%if %{with mingw}
%files -n mingw32-libwebp
%license PATENTS COPYING
%{mingw32_bindir}/cwebp.exe
%{mingw32_bindir}/dwebp.exe
%{mingw32_bindir}/gif2webp.exe
%{mingw32_bindir}/img2webp.exe
%{mingw32_bindir}/webpinfo.exe
%{mingw32_bindir}/webpmux.exe
%{mingw32_bindir}/libwebp-7.dll
%{mingw32_bindir}/libwebpdecoder-3.dll
%{mingw32_bindir}/libwebpdemux-2.dll
%{mingw32_bindir}/libwebpmux-3.dll
%{mingw32_bindir}/libsharpyuv-0.dll
%{mingw32_includedir}/webp/
%{mingw32_libdir}/pkgconfig/libwebp.pc
%{mingw32_libdir}/pkgconfig/libwebpdecoder.pc
%{mingw32_libdir}/pkgconfig/libwebpdemux.pc
%{mingw32_libdir}/pkgconfig/libwebpmux.pc
%{mingw32_libdir}/pkgconfig/libsharpyuv.pc
%{mingw32_libdir}/cmake/WebP/
%{mingw32_libdir}/libwebp.dll.a
%{mingw32_libdir}/libwebpdecoder.dll.a
%{mingw32_libdir}/libwebpdemux.dll.a
%{mingw32_libdir}/libwebpmux.dll.a
%{mingw32_libdir}/libsharpyuv.dll.a

%files -n mingw64-libwebp
%license PATENTS COPYING
%{mingw64_bindir}/cwebp.exe
%{mingw64_bindir}/dwebp.exe
%{mingw64_bindir}/gif2webp.exe
%{mingw64_bindir}/img2webp.exe
%{mingw64_bindir}/webpinfo.exe
%{mingw64_bindir}/webpmux.exe
%{mingw64_bindir}/libwebp-7.dll
%{mingw64_bindir}/libwebpdecoder-3.dll
%{mingw64_bindir}/libwebpdemux-2.dll
%{mingw64_bindir}/libwebpmux-3.dll
%{mingw64_bindir}/libsharpyuv-0.dll
%{mingw64_includedir}/webp/
%{mingw64_libdir}/pkgconfig/libwebp.pc
%{mingw64_libdir}/pkgconfig/libwebpdecoder.pc
%{mingw64_libdir}/pkgconfig/libwebpdemux.pc
%{mingw64_libdir}/pkgconfig/libwebpmux.pc
%{mingw64_libdir}/pkgconfig/libsharpyuv.pc
%{mingw64_libdir}/cmake/WebP/
%{mingw64_libdir}/libwebp.dll.a
%{mingw64_libdir}/libwebpdecoder.dll.a
%{mingw64_libdir}/libwebpdemux.dll.a
%{mingw64_libdir}/libwebpmux.dll.a
%{mingw64_libdir}/libsharpyuv.dll.a
%endif

%changelog
* Mon Jan 12 2026 NiceOS Team <niceos@ncsgp.ru> - 1.6.0-1
- Initial build for NiceOS (Первая сборка для НАЙС.ОС)
