# Lilly-Clothes

RimWorld 1.7용 현대 여성 의상 및 외형 꾸미기 모드입니다.

## 개발 목표

현대적인 여성 의상으로 폰의 외형을 꾸미는 것이 목적입니다. 전투력이나 생존 성능을 높이는 장비가 아닙니다. 의상은 프로젝트 전용 착용 레이어를 사용하며, 내구도와 아이템에 필수적인 값 외에는 성능 보너스를 부여하지 않습니다.

## 체형 및 머리 기준 이미지

의상 텍스처의 크기와 위치를 맞추기 위한 기준 자료는 기존 LillyDress 저장소의 다음 경로입니다.

- [폰의 머리 및 체형 텍스처](https://github.com/RimWorldLilly/LillyDress/tree/main/Textures/body)

이 폴더의 실제 PNG 파일명, 픽셀 크기, 투명 영역, 체형 변형 및 방향 규칙을 먼저 조사한 뒤 의상 오버레이를 제작합니다. 확인되지 않은 크기나 오프셋을 추측하지 않습니다.

기준 텍스처는 정렬과 착용 형태를 확인하는 참조 자료입니다. 별도 결정 없이 기준 폰 텍스처 자체를 새 모드에 복사하거나 수정하지 않습니다.

## 현재 개발 상태

- RimWorld 1.7을 대상으로 합니다.
- 현대 여성 의상 추가가 핵심 범위입니다.
- 초기 구조는 XML Def와 이미지 텍스처를 우선 검토합니다. C# 코드와 Harmony 의존성은 필요한 근거와 요구사항이 생기기 전까지 추가하지 않습니다.
- 의상 PNG 한 장의 가로·세로 크기는 각각 최대 192px(192×192px)입니다. 방향별 파일도 각각 이 제한을 지킵니다.
- 일반 의상은 자체 ApparelLayerDef를 사용합니다. 머리 장식품은 RimWorld 1.7의 체형 접미사 생략 규칙 때문에 기본 `Overhead` 레이어를 사용합니다.
- 모든 장비는 `LillyClothes_EquipmentBase`를 공통 부모로 하고, `LillyClothes_HeadwearBase` 또는 `LillyClothes_ClothingBase`를 상속합니다.
- 초기 일반 의상은 Female 체형만 제작합니다. 모자·헤드기어 등 머리 장식품은 성별·체형 변형 없이 방향별 그래픽만 제작합니다.
- 새 모드의 PackageId는 Lilly.Clothes입니다. 기존 [LillyDress](https://github.com/RimWorldLilly/LillyDress)는 Lilly.Dress로 변경합니다.
- 하라주쿠·고딕 블랙·스위트 핑크 로리타 드레스 3종과 일반옷 계열 크림 프릴 원피스와 LillyDress에서 복사한 드레스 6종·헤드드레스 5종의 Def, 아이콘과 방향별 착용 텍스처가 추가되었습니다. 게임 내 착용 테스트는 아직 실행하지 않았습니다.

## Def 상속 구조

- `LillyClothes_EquipmentBase`: `ApparelMakeableBase`를 상속하는 모드 공통 추상 Def입니다. Fabric 재료, 재료 수량 45, 최대 내구도 100, 제작 작업량 2400을 공통 설정하며, 개별 아이템은 필요한 경우 재정의할 수 있습니다.
- `LillyClothes_HeadwearBase`: 머리 장식품용 추상 Def입니다. `UpperHead`와 `Overhead`를 사용합니다.
- `LillyClothes_ClothingBase`: 일반 의상용 추상 Def입니다. 기본 몸 부위 그룹과 `LillyClothes_Layer_Outer`를 제공하며, 개별 아이템은 실제 디자인에 맞게 덮는 부위와 레이어를 재정의해야 합니다.
- 실제 아이템은 추상 Def 중 하나를 상속하고 `defName`, 이름, 아이콘 경로, 착용 그래픽 경로, 아이템별 질량 등을 지정합니다. 기본 재료·재료 수량·내구도·작업량은 공통 부모에서 상속하며, 예외적인 아이템만 개별 재정의합니다.

## 아이콘 및 파일명 규칙

모든 아이템은 인벤토리 아이콘과 착용 그래픽을 준비합니다. 초기 일반 의상은 Female 변형만 제작하며, 모자·헤드기어 같은 머리 장식품은 성별·체형 변형 없이 방향별 그래픽만 제작합니다. 구체적인 경로와 예시는 [의상 아트 제작 스킬](.agents/skills/rimworld-apparel-art/SKILL.md)을 따릅니다.

## 게임 밸런스 및 이미지 규칙

- 목적은 외형 꾸미기이며 이동 속도, 방어력, 단열, 독성·진공 저항 등 성능 보너스를 추가하지 않습니다.
- 내구도와 아이템에 필수적인 값만 사용합니다. 불필요한 능력치 오버라이드를 만들지 않습니다.
- 각 최종 의상 PNG의 캔버스 크기는 가로·세로 각각 192px 이하입니다.
- 레이어 정의는 프로젝트 전용 고유 ID를 사용하고, 함께 착용할 의상 종류에 따라 실제 표시 순서를 검증합니다.

## 개발 문서

- [AI 작업 가이드](AI_WORK_GUIDE.md)
- [의상 아트 제작 스킬](.agents/skills/rimworld-apparel-art/SKILL.md)
- [개발 계획](plan.md)
- [RimWorldModBase 공통 개발 지침](https://github.com/RimWorldLilly/RimWorldModBase/blob/master/README.MD)


## 이미지 제작 절차

불필요한 이미지 생성을 줄이기 위해 최초 샘플 이미지는 1장만 만든 뒤 곧바로 실제 게임용 의상 PNG를 제작합니다. 여러 후보·컨셉 보드·중간 렌더는 사용자가 요청한 경우에만 생성합니다. 자세한 규칙은 [의상 아트 제작 스킬](.agents/skills/rimworld-apparel-art/SKILL.md)을 따릅니다.


## 연구 및 제작 기술 제한

외형 꾸미기용 의상은 기본적으로 연구 선행 조건과 제작 기술 레벨 제한 없이 설계합니다. 사용자가 특정 의상에 제한을 명시적으로 요청한 경우에만 연구 선행 조건이나 제작 기술 요구사항을 추가합니다.


## 측면 의상 정렬

측면 바디 원본이 기울어져 있으면 의상도 같은 방향과 정도로 기울여 제작합니다. 의상만 수직으로 세우지 않으며, 어깨선·허리선·옷자락과 주름까지 바디 자세에 맞춰 정렬합니다. 실제 각도는 원본 PNG를 측정해 결정합니다.


## 전용 제작 작업대

- Def: `LillyClothes_TailoringBench` (`Defs/Buildings/Building_LillyClothes.xml`)
- 전기가 필요 없는 1×1 수동 재봉 작업대입니다.
- 작업대 Def만 추가했으며, 개별 의상 RecipeDef 및 작업대 연결은 아직 추가하지 않았습니다.
- 그래픽 경로는 `Things/Building/Production/LillyClothes_TailoringBench`이며 해당 텍스처는 별도 제작이 필요합니다.


## 폰 기본 몸체 숨기기

모드 옵션에서 **Lilly-Clothes 의상 착용 시 기본 몸체 숨기기**를 켜면 Lilly-Clothes에서 제공하는 일반 의상을 하나 이상 착용한 폰의 기본 몸체 그래픽만 숨깁니다.

- 기본값은 끄기이며, 기존 표시 동작을 유지합니다.
- Lilly-Clothes의 모자·헤드기어(Overhead 레이어)만 착용한 경우에는 몸체를 숨기지 않습니다.
- 머리, 헤어, 모자, 의상 및 다른 렌더 노드는 그대로 표시합니다.
- 의상을 벗거나 다른 모드 의상만 착용하면 기본 몸체가 다시 표시됩니다.
- 폰 초상화에도 동일한 설정이 적용됩니다.
