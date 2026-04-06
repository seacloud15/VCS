# VCS — Vehicle Control System (AMR Fleet Manager)

## 프로젝트 개요

VDA 5050 v3.0.0 표준을 기반으로 하는 AMR(Autonomous Mobile Robot) 군집 관제 시스템입니다.
이기종 로봇 간의 상호 운용성을 확보하고, 중앙 집중형 플릿 관리(Fleet Control)를 구현합니다.

## 표준 및 프로토콜

- **표준**: VDA 5050 v3.0.0
- **전송 프로토콜**: MQTT 3.1.1+
- **데이터 형식**: JSON (스키마 검증 포함)
- **안전 표준**: ISO 3691-4 (기능 안전은 별도 준수 — VDA5050 범위 밖)

### MQTT 토픽 구조

```
{interfaceName}/{majorVersion}/{manufacturer}/{serialNumber}/{topic}

예시: vda5050/v3/MakerX/AMR-001/state
```

### 주요 메시지 토픽

| 방향 | 토픽 | 설명 |
|------|------|------|
| VCS → Robot | `.../order` | 이동 명령 (노드/엣지 기반 경로) |
| VCS → Robot | `.../instantActions` | 즉시 실행 액션 |
| Robot → VCS | `.../state` | 로봇 상태 (위치, 배터리, 오류 등) |
| Robot → VCS | `.../visualization` | 고빈도 위치 스트림 |
| Robot → VCS | `.../connection` | 온라인/오프라인 연결 상태 |
| VCS → Robot | `.../factsheet` | 로봇 사양 요청 |

## 아키텍처 원칙

- VCS는 Order(order + instantActions)를 통해 로봇을 제어
- 로봇은 State/Visualization을 통해 현재 상태를 보고
- 교통 제어(경로 최적화, 교착 해소)는 VCS 책임
- 연결 끊김 시 로봇은 현재 노드에서 안전 정지

## 핵심 개념

- **Node**: 로봇이 정지하거나 경유할 수 있는 위치 포인트
- **Edge**: 두 노드를 연결하는 경로 세그먼트
- **Order**: 노드와 엣지의 시퀀스로 구성된 이동 명령
- **Action**: 노드/엣지에서 실행되는 작업 (리프팅, 충전 등)
- **Horizon**: 아직 로봇이 받지 않은 미래 경로 (Base + Horizon 구분)

## 개발 가이드라인

### 코드 스타일
- 커밋 메시지: `type(scope): description` (Conventional Commits)
- 브랜치 전략: `main` (안정), `dev` (통합), `feat/*`, `fix/*`, `refactor/*`

### 보안 주의사항
- `.env` 파일에 MQTT 브로커 자격증명 보관 — 절대 커밋 금지
- `config/local*.yaml`은 gitignore 처리됨
- TLS/SSL 인증서는 `secrets/` 디렉터리에 보관 — 절대 커밋 금지

### 테스트
- 단위 테스트: 메시지 파싱/직렬화, 상태 머신 전이
- 통합 테스트: MQTT 브로커 포함 E2E 시나리오
- 실제 브로커(Mosquitto/EMQX) 사용 권장 — mock 브로커 지양

## 참고 문서

- [VDA5050.md](VDA5050.md) — VDA 5050 v3.0.0 단계별 학습 가이드 (프로젝트 내)
- VDA 5050 공식 사양: VDA e.V. 발행
- ISO 3691-4: 무인 산업 트럭 안전 요구사항
