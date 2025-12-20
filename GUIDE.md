# 안드로이드 APK 빌드 가이드

PC에 Flutter 설치 없이, **GitHub**를 이용해 자동으로 APK를 만드는 방법입니다.

## 1. GitHub 저장소 만들기
1. [GitHub](https://github.com)에 로그인합니다.
2. 우측 상단의 `+` 버튼 -> **New repository**를 클릭합니다.
3. 저장소 이름(예: `yt-downloader`)을 입력하고 **Create repository**를 누릅니다. (Public/Private 상관없음)

## 2. 코드 업로드
작성된 코드를 GitHub에 올립니다. (Git이 설치되어 있다고 가정)

터미널(CMD/PowerShell)을 열고 프로젝트 폴더(`c:/Users/Lee/Documents/dev/YTDownloader`)에서 다음을 입력하세요:

```bash
git init
git add .
git commit -m "First commit: Android YT Downloader"
git branch -M main
# 아래 URL은 본인이 만든 GitHub 저장소 주소로 바꿔야 합니다!
git remote add origin https://github.com/YOUR_USERNAME/yt-downloader.git
git push -u origin main
```

## 3. APK 다운로드
1. 코드를 푸시하고 나면, GitHub 저장소의 **Actions** 탭으로 이동합니다.
2. **Build Android APK**라는 워크플로우가 자동으로 실행 중일 것입니다 (노란색 아이콘).
3. 약 5~10분 후 초록색 체크표시✅가 뜨면 빌드가 완료된 것입니다.
4. 해당 항목을 클릭하고 아래 **Artifacts** 섹션에서 `app-release`를 다운로드하세요.
5. 압축을 풀면 `.apk` 파일이 나오며, 이를 폰에 넣고 설치하면 됩니다.

> **직접 열기 링크**: 자신의 GitHub 저장소가 `https://github.com/USER/REPO`라면, 브라우저에서 `https://github.com/USER/REPO/actions/workflows/build.yml` 주소로 바로 접속하면 최근 빌드 실행 목록과 `app-release.apk` 아티팩트를 확인할 수 있습니다. (예: `USER=yourname`, `REPO=yt-downloader`)

> **참고**: 처음 설치 시 구글 플레이 프로텍트가 경고를 띄울 수 있습니다. "무시하고 설치"를 누르시면 됩니다.
