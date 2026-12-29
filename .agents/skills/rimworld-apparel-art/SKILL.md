---
name: rimworld-apparel-art
description: Read when inspecting pawn body/head reference sprites, creating or editing RimWorld apparel textures, aligning clothing to body types, defining apparel graphics, or validating worn clothing in-game.
---

# RimWorld 의상 텍스처 및 착용 그래픽 제작 스킬

## 목적과 단일 기준

이 스킬은 Lilly-Clothes 의상 아트 작업의 시작점과 작업 순서만 안내한다. 수치, 체형, 레이어, 파일 규칙, 프리뷰 규격, 승인 절차를 여기에서 별도로 정의하지 않는다.

- **모든 아트 규칙:** [AI 작업 가이드](../../../AI_WORK_GUIDE.md)의 단일 기준표와 의상 아트 절
- **수치 검증:** `tools/review_tool.py --audit-item <Item>` 및 내부 `audit_item`
- **프로젝트 사용·Def 개요:** [README](../../../README.md), [한국어 README](../../../README.ko.md), [영어 README](../../../README.en.md)
- **공통 RimWorld 개발 규칙:** [RimWorldModBase](https://github.com/RimWorldLilly/RimWorldModBase)

이 스킬의 요약과 링크가 가이드와 다르게 보이면 AI 작업 가이드와 검증 도구를 우선한다.

## 기준 이미지

저장소의 `docs/body-reference/`에서 실제 파일을 직접 확인한다.

- 일반 의상 몸체: `Naked_Thin_south.png`, `Naked_Thin_north.png`, `Naked_Thin_east.png`
- 측면 보조 캔버스: `Naked_Thin_east_rf.png`
- 헤드웨어 정렬: 방향에 맞는 `Matriarch_*.png` 헤어 기준 이미지

제작 전 현재 파일의 크기, 알파 영역, 좌표와 방향을 확인한다. 몸체·머리 원본은 수정하거나 게임용 의상 텍스처에 합쳐 넣지 않는다. 기준 PNG에 접근하지 못하면 수치를 추측하지 말고 접근 불가 사실을 보고한다.

## 제작 순서

1. 사용자가 제공한 참고 이미지를 보고 아이템 종류·실루엣·색·주요 장식·소매 길이를 텍스트로 정리한다. 기존 아이템과 중복되는지도 확인한다.
2. 기준 Thin 몸체와 방향별 기준 이미지를 검토하고, AI 작업 가이드의 단일 기준표를 적용한다.
3. **샘플 이미지는 최초 1장만 생성한다.** 별도 요청이 없으면 컨셉 변형, 각도별 컨셉, 비교 이미지, 추가 시안을 만들지 않는다.
4. 샘플을 사용자에게 제시한다. 사용자가 수정하지 않았거나 응답하지 않았다는 이유로 승인·통과 처리하지 않는다.
5. 사용자 지시와 승인 범위에 맞춰 인벤토리 아이콘 및 필요한 방향별 게임용 PNG를 만든다.
6. 아이콘·방향 파일·Def의 `texPath`와 `wornGraphicPath` 연결을 확인한다. 일반 의상과 헤드웨어의 부모 Def·레이어·부위 그룹은 실제 `Defs/Apparel/Apparel_Base.xml`을 확인한다.
7. `py -3 tools/review_tool.py --audit-item <Item>`로 아이템 검사를 실행한다. 실패·경고를 수정하고 다시 검사한다. 수치 검사를 별도 스크립트나 육안 판단으로 대체하지 않는다.
8. 합성 프리뷰와 가능하면 게임 내 착용·회전 테스트를 확인한다. 게임 테스트를 하지 못했다면 미실시 사실을 보고한다.

## RimWorld Def 주의사항

- 상속 구조는 `ApparelMakeableBase → LillyClothes_EquipmentBase → LillyClothes_ClothingBase` 또는 `LillyClothes_HeadwearBase`를 확인한다.
- 헤드웨어는 `FullHead`와 RimWorld 기본 `Overhead`를 사용한다.
- 일반 의상은 부모의 공통 `bodyPartGroups`를 상속한다. 벨트·브로치 등 제한된 부위만 덮는 장식품만 전체 목록을 `Inherit="False"`로 재정의한다.
- 인벤토리 그래픽은 `graphicData.texPath`, 착용 그래픽은 `apparel.wornGraphicPath`에 연결한다. 확장자와 방향 접미사를 Def 경로에 넣지 않는다.
- 헤어스타일은 의상 ThingDef가 아닌 별도 HairDef 영역이다. [헤어 아트 스킬](../rimworld-hairstyle-art/SKILL.md)을 사용한다.
- 성능·전투 보너스나 새로운 제작 제한을 임의로 추가하지 않는다.

## 프리뷰와 승인

- 개별 의상 프리뷰 경로·크기는 AI 작업 가이드의 기준표를 따른다. 헤드웨어와 헤어 프리뷰는 각각 `docs/previews/headwear/`, `docs/previews/hair/`를 사용한다.
- 한 번에 한 아이템의 프리뷰와 파일명을 함께 보여준다. 수정 프리뷰는 이전 파일과 혼동되지 않게 새 파일명으로 제시한다.
- 프리뷰가 존재한다는 사실은 사용자 승인이 아니다. 명시적으로 통과시킨 항목만 통과·예외 목록에 등록한다.
- 커밋 시점은 사용자가 정한다. 별도 지시 없이 기본 브랜치에 커밋하거나 병합하지 않는다.

## 문서·파일 변경 범위

그림 제작 중에는 무관한 문서 정리를 진행하지 않는다. 다만 Def 구조, 지원 범위, 레이어, 의존성, 설치·사용 방식 또는 검증 기준이 바뀌면 AI 작업 가이드와 한국어·영어 README를 함께 갱신한다. 아트 기준 변경이면 이 스킬의 요약·링크도 동기화한다.

원본 이미지 정리·중복 처리·파일 이동은 기본 dry-run이다. 대상 목록을 먼저 보여주고 삭제·덮어쓰기 전 백업을 만든다. 사용자 확인 없이 원본 파일을 삭제하지 않는다.
