# Lilly-Clothes

RimWorld 1.7용 현대 여성 의상 모드입니다.

## 개발 목표

현대적인 여성 의상을 RimWorld 폰이 자연스럽게 착용할 수 있도록 추가하는 것이 목표입니다. 의상 디자인과 수량, 세부 의상 종류, 제작 재료 및 능력치는 아직 확정되지 않았습니다.

## 체형 및 머리 기준 이미지

의상 텍스처의 크기와 위치를 맞추기 위한 기준 자료는 기존 LillyDress 저장소의 다음 경로입니다.

- [폰의 머리 및 체형 텍스처](https://github.com/RimWorldLilly/LillyDress/tree/main/Textures/body)

이 폴더의 실제 PNG 파일명, 픽셀 크기, 투명 영역, 체형 변형 및 방향 규칙을 먼저 조사한 뒤 의상 오버레이를 제작합니다. 확인되지 않은 크기나 오프셋을 추측하지 않습니다.

기준 텍스처는 정렬과 착용 형태를 확인하는 참조 자료입니다. 별도 결정 없이 기준 폰 텍스처 자체를 새 모드에 복사하거나 수정하지 않습니다.

## 현재 개발 상태

- RimWorld 1.7을 대상으로 합니다.
- 현대 여성 의상 추가가 핵심 범위입니다.
- 초기 구조는 XML Def와 이미지 텍스처를 우선 검토합니다. C# 코드와 Harmony 의존성은 필요한 근거와 요구사항이 생기기 전까지 추가하지 않습니다.
- 실제 의상 목록, 체형별 지원 범위, 방향별 텍스처 구성 및 제작 밸런스는 조사·설계 중입니다.
- 기존 [LillyDress](https://github.com/RimWorldLilly/LillyDress)와의 관계 및 PackageId는 확정 전입니다. 기존 모드와 별개로 함께 설치되는 모드인지, 기존 모드의 후속 저장소인지 확인한 뒤 결정합니다.

## 개발 문서

- [AI 작업 가이드](AI_WORK_GUIDE.md)
- [의상 아트 제작 스킬](.agents/skills/rimworld-apparel-art/SKILL.md)
- [개발 계획](plan.md)
- [RimWorldModBase 공통 개발 지침](https://github.com/RimWorldLilly/RimWorldModBase/blob/master/README.MD)

