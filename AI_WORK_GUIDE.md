# AI_WORK_GUIDE.md — Lilly-Clothes

> 작업을 시작할 때 이 저장소의 README.md 전체를 먼저 읽는다. 이어서 [RimWorldModBase 공통 개발 규칙](https://github.com/RimWorldLilly/RimWorldModBase/blob/master/README.MD)을 확인하고, 현재 작업에 해당하는 SKILL.md를 직접 읽는다.
>
> AI 환경이 .agents/skills/를 자동으로 탐색·로드한다고 가정하지 않는다. 자동 로드가 확인되지 않으면 해당 스킬 파일을 직접 연다.

이 문서는 Lilly-Clothes 프로젝트 고유의 정보만 관리한다. 공통 RimWorld 개발·빌드·버전·문서 규칙을 복사하지 말고 RimWorldModBase의 README.MD와 작업별 스킬을 기준으로 한다.

## 1. 프로젝트 개요

| 항목 | 값 |
|---|---|
| 프로젝트 | Lilly-Clothes |
| GitHub | https://github.com/RimWorldLilly/Lilly-Clothes |
| 기본 브랜치 | main |
| 대상 게임 | RimWorld 1.7 |
| 개발 방향 | 현대 여성 의상 및 외형 꾸미기 |
| 초기 구현 방향 | XML Def + 이미지 텍스처 우선 검토 |
| C# / Harmony | 현재 요구사항으로 확정되지 않음 |
| PackageId | Lilly.Clothes |
| 상태 | 추상 ThingDef 기반 구조 추가 단계 |

### PackageId 및 기존 모드 분리

사용자가 확정한 식별자:
- 이 저장소 Lilly-Clothes: Lilly.Clothes
- 기존 저장소 LillyDress: Lilly.Dress

기존 LillyDress의 About/About.xml은 Lilly.Dress로 변경한다. 두 모드가 동일한 PackageId를 사용하지 않도록 한다.

## 2. 확정된 사용자 요구사항

1. RimWorld 1.7용 현대 여성 의상 모드를 제작한다.
2. 기존 LillyDress 저장소의 Textures/body 폴더에 있는 폰의 머리 및 체형 텍스처를 착용 형태와 정렬을 확인하는 기준으로 사용한다.
3. 기준 체형에 맞는 의상 텍스처를 제작한다. 실제 픽셀 크기와 위치는 원본 PNG를 확인한 뒤 결정한다.
4. 모드의 목적은 외형 꾸미기다. 성능·전투 밸런스 보너스를 부여하지 않는다.
5. 자체 ApparelLayerDef ID를 사용한다.
6. 최종 의상 PNG는 가로·세로 각각 최대 192px로 제한한다.
7. 초기 일반 의상은 Female 체형만 제작한다. 모자·헤드기어 등 머리 장식품은 성별·체형 구분 없이 방향별 그래픽만 제작한다.

다음 사항은 아직 확정되지 않았다.

- 의상 종류, 개수, 세트 구성
- 체형별 별도 텍스처가 필요한지 여부와 지원할 체형 범위
- 방향별 텍스처 파일 구성과 실제 파일명 규칙
- 상의·하의·전신 의상의 구분과 자체 레이어 세분화
- 제작 재료, 제작 작업대, 가격 및 아이템 필수 속성
- C# 코드 또는 외부 프레임워크의 필요 여부

이 항목을 AI가 임의로 확정하지 않는다. 근거가 충분한 기술적 세부사항은 조사 후 제안하고, 콘텐츠·밸런스 결정은 사용자 확정 사항으로 관리한다.

## 3. 참고 텍스처 및 아트 제작 규칙

기준 저장소 경로:

- https://github.com/RimWorldLilly/LillyDress/tree/main/Textures/body

의상 이미지 생성 또는 편집을 시작하기 전에 [rimworld-apparel-art 스킬](.agents/skills/rimworld-apparel-art/SKILL.md)을 읽는다.

특히 다음을 지킨다.

- 참고 폴더의 실제 파일 목록을 확인한다. 파일명, 이미지 크기, 알파 채널, 투명 영역, 방향, 체형별 변형을 조사한다.
- 확인하지 않은 해상도, 원점, 피벗, 기준선, 팔·다리 위치를 추측하지 않는다.
- 원본 머리·몸체 이미지는 수정하지 않는다. 별도 승인 전까지 새 모드의 의상 텍스처에 폰 몸체를 합쳐 넣지 않는다.
- 의상은 투명 배경의 착용 오버레이로 제작하고, 기준 폰 이미지와 합성하여 정렬을 확인한다.
- 최종 의상 PNG의 캔버스 가로·세로는 각각 192px 이하여야 한다. 방향별 파일에도 각각 적용하며 192px를 초과하는 아틀라스나 단일 이미지를 배포하지 않는다.
- 픽셀 아트의 선명한 경계와 원본의 픽셀 밀도를 유지한다. 부드러운 리사이즈, 안티앨리어싱, 흐림 효과를 임의로 적용하지 않는다.
- 여러 체형을 지원한다고 선언하기 전에 실제 기준 이미지 전부에 합성 검사를 수행한다.
- 정면·후면·측면 및 게임의 실제 회전 방향을 확인한다. 방향 파일의 수와 서픽스는 RimWorld 1.7의 실제 그래픽 로딩 규칙과 프로젝트 Def를 확인한 뒤 결정한다.
- 텍스처 기준 자료에 접근하지 못하면 이를 명시하고, 정확한 텍스처 제작이 완료된 것처럼 보고하지 않는다.

## 4. 프로젝트 파일과 구조

현재 실제 Def 기반 구조는 `Defs/Apparel/Apparel_Base.xml`과 `Defs/Apparel/Apparel_Layers.xml`이다. 아직 구체적인 의상 아이템 Def와 Textures 리소스는 없다. Languages, Build 스크립트 또는 C# 프로젝트도 추가되지 않았다.

## 5. ThingDef 상속 구조

- `LillyClothes_EquipmentBase`는 `ApparelMakeableBase`를 부모로 하는 모든 의류형 장비의 공통 추상 Def다. 현재 공통 설정은 내구도 사용뿐이며 전투·이동·환경 성능 스탯, 임의의 재료·가격·제작 속성을 추가하지 않는다.
- `LillyClothes_HeadwearBase`는 `LillyClothes_EquipmentBase`를 상속한다. 기본 적용 부위는 `UpperHead`, 레이어는 `Overhead`다.
- `LillyClothes_ClothingBase`는 `LillyClothes_EquipmentBase`를 상속한다. 일반 의류용 기본 bodyPartGroups와 `LillyClothes_Layer_Outer`를 제공한다. 개별 아이템은 실제 덮는 부위와 조합 설계에 따라 `bodyPartGroups`와 `layers`를 명시적으로 재정의한다.
- 구체 의상은 위 두 범주 중 하나를 상속한다. 추상 Def에 아이템별 이름, 아이콘, 착용 그래픽 경로, 재료 또는 제작 작업량을 임의로 넣지 않는다.
- RimWorld 1.7의 `ApparelGraphicRecordGetter.TryGetGraphicApparel`은 마지막 착용 레이어가 실제 `Overhead` 또는 `EyeCover` Def와 동일한 경우 체형 접미사를 추가하지 않는다. 따라서 머리 장식품은 방향별 텍스처만 사용하도록 `Overhead`를 유지한다.
- 일반 의류는 `LillyClothes_Layer_Outer`를 기본 사용한다. 상의·하의·전신 의류 간 동시 착용 조합은 개별 Def와 추가 레이어를 설계할 때 결정하고 게임에서 확인한다.

## 6. 의상 레이어 및 게임 밸런스 정책

### 5.1 외형 꾸미기 목적

이 모드는 외형 꾸미기가 목적이다. 의상을 입었다는 이유로 폰의 전투력·생산력·이동력·생존력이 올라가서는 안 된다.

- 내구도(MaxHitPoints 등 실제 1.7에서 확인한 내구도 필드)와 아이템 생성·취급에 필수적인 값만 설정한다.
- 이동 속도, 작업 속도, 운반량, 조작 능력, 방어력, 보온·단열, 독성 환경 저항, 진공 저항, 면역, 기분 등 성능을 높이는 스탯·컴프·능력치를 추가하지 않는다.
- 기본 게임의 값이 적용되는 속성은 불필요하게 덮어쓰지 않는다.
- 기존 LillyDress의 치트 성능 스탯을 복사하거나 상속하지 않는다.
- 아이템의 mass, market value, stuff 및 recipe 등 게임에서 아이템을 정의·획득하는 데 필요한 속성은 실제 1.7 기준을 확인해 필요한 만큼만 설정한다. 이 값도 임의의 성능 보너스로 사용하지 않는다.

### 5.2 자체 착용 레이어

- 의상은 이 모드 전용 ApparelLayerDef ID를 사용한다. Def 이름은 프로젝트 고유 접두사 LillyClothes_로 관리한다.
- 일반 의류는 바닐라·다른 모드의 일반 레이어 ID를 직접 재사용하지 않고 프로젝트 전용 레이어를 사용한다. 단, 모자·머리 장식품은 RimWorld 1.7의 체형 접미사 생략 동작을 위해 기본 `Overhead` 레이어를 예외적으로 사용한다.
- 서로 함께 착용해야 하는 의류 종류는 별도의 프로젝트 레이어로 구분하고, 같은 슬롯에서 동시에 착용할 수 없어야 하는 의류는 의도에 맞게 같은 레이어를 사용한다.
- 하나의 의상마다 무조건 별도 레이어를 만들지는 않는다. 조합 가능한 의상 슬롯 기준으로 분류한다.
- 실제 Def 경로, 상속 구조, drawOrder 및 RimWorld 1.7의 레이어 정렬 방식은 게임 데이터와 검증된 XML에서 확인한다. 조사 없이 XML 필드나 순서를 추측하지 않는다.
- 기존 의상 및 다른 모드와 함께 착용하는 테스트로 레이어 충돌과 그리기 순서를 검증한다.

## 7. 구현 원칙

- 가능한 한 XML Def와 텍스처만으로 구현한다. 필요한 기능이 XML만으로 가능한지 RimWorld 1.7의 실제 Def와 기존 동작을 확인한다.
- ThingDef의 부모, apparel 설정, 착용 부위 그룹, 자체 레이어, 그래픽 경로, 내구도, 필수 아이템 값, 제작법 및 재료는 실제 1.7 기준 예제와 참조를 조사한 다음 작성한다.
- 최종 의상 PNG는 각 파일별 가로·세로 모두 192px 이하여야 한다.
- 필드나 Def 이름을 기억에 의존해 추측하지 않는다.
- 모든 의상은 서로 구분되는 고유 defName과 텍스처 경로를 사용한다.
- 원본 참고 모드의 Def, 텍스처 또는 설명을 무단으로 그대로 복사하지 않는다. 재사용이 필요하면 원본 파일, 라이선스, 저작권 및 사용자 의도를 확인한다.
- C#이 필요해지는 경우에만 공통 RimWorld 개발·빌드 스킬과 Build.bat / GitHub Actions 규칙을 추가 적용한다. XML·텍스처만 사용하는 동안 C# 전용 구성을 억지로 만들지 않는다.

## 8. 검증 기준

각 의상은 최소한 다음을 확인한다.

1. 실제 기준 체형 이미지 위에 합성했을 때 위치와 크기가 맞는가?
2. 목, 어깨, 팔, 허리, 골반, 다리 및 신발 주변에 부자연스러운 틈이나 겹침이 없는가?
3. 지원 대상으로 선언한 체형과 머리에서 동일한 의상 디자인이 자연스럽게 보이는가?
4. 정면·후면·좌우 측면에서 방향과 레이어 순서가 자연스러운가?
5. RimWorld 1.7에서 Def와 텍스처가 정상 로드되는가?
6. 폰이 착용·해제·이동·회전할 때 텍스처가 깨지거나 보라색으로 표시되지 않는가?
7. 다른 의상과 함께 착용했을 때 의류 레이어 및 가림 규칙이 예상대로 작동하는가?

텍스처 합성 검사, XML 구조 확인, 게임 로드 확인 및 실제 착용 확인은 서로 다른 검증 단계로 기록한다.

## 9. 문서 및 진행 상태

- 사용자 요구사항, 실제 확인 결과 및 미확인 사항을 구분한다.
- 의상 목록이나 디자인이 확정되면 plan.md와 이 가이드를 함께 갱신한다.
- 새로운 체형 또는 방향을 지원하게 되면 아트 제작 스킬의 검증 목록도 갱신한다.
- Def, 텍스처, 지원 범위, 의존성 및 알려진 문제를 변경하면 README.ko.md와 README.en.md도 같은 작업에서 맞춘다.
- 공통 버전, CHANGELOG 및 커밋 규칙은 RimWorldModBase의 관련 문서를 따른다.
- PackageId는 Lilly.Clothes로 확정되었다. 새 저장소의 About/About.xml에 이 값을 사용한다. 기존 LillyDress의 PackageId는 Lilly.Dress로 분리한다.

## 10. 작업 시작 전 체크리스트

- [ ] 저장소 메인 README.md를 읽었다.
- [ ] RimWorldModBase 공통 README.MD를 읽었다.
- [ ] 현재 작업에 필요한 SKILL.md를 직접 읽었다.
- [ ] 수정 대상 파일과 관련 Def·텍스처·경로를 실제로 확인했다.
- [ ] 참조 체형의 PNG 크기와 정렬 정보를 확인했다.
- [ ] 미확인 사항을 확정 사실로 기록하지 않았다.
- [ ] 사용자 확정 디자인과 콘텐츠 범위를 유지했다.
- [ ] 일반 의상은 초기 범위인 Female 변형만 제작한다.
- [ ] 모자·헤드기어는 방향별 그래픽만 제작하고 체형·성별 변형을 중복 생성하지 않는다.
- [ ] 최종 의상 PNG가 가로·세로 각각 192px 이하이다.
- [ ] 자체 ApparelLayerDef ID를 사용하고 겹쳐 입기 및 그리기 순서를 확인했다.
- [ ] 내구도·필수 아이템 값 외에 성능 보너스를 추가하지 않았다.
- [ ] 검증하지 않은 결과를 완료 처리하지 않았다.


## 아이콘 및 파일명 규칙

모든 의상 아이템은 게임 인벤토리에서 표시될 아이콘을 반드시 가져야 한다. 폰에 입혀지는 그래픽만 있고 아이콘이 없는 상태는 완료로 보지 않는다.

- 기본 아이콘 파일은 `<ItemName>.png`이며, `graphicData.texPath`가 이 기본 파일을 참조한다.
- 착용 그래픽은 `apparel.wornGraphicPath`로 연결한다. 기존 LillyDress의 대표 Def에서는 `graphicData.texPath`와 `wornGraphicPath`가 같은 파일명 stem을 사용한다.
- 방향별 착용 파일은 `<ItemName>_east.png`, `<ItemName>_north.png`, `<ItemName>_south.png` 패턴을 사용한다.
- 일반 의상은 초기 단계에서 `Female`만 지원한다. 필요한 체형별 파일은 `<ItemName>_Female_<Direction>.png` 형식으로 만든다. `Male`, `Fat`, `Hulk`, `Thin` 등 다른 변형은 사용자가 지원 범위를 확장하기 전까지 만들지 않는다.
- 모자·헤드기어 등 머리 장식품은 성별·체형별 파일을 만들지 않고 `_east`, `_north`, `_south` 방향별 그래픽만 준비한다. 기본 `<ItemName>.png` 인벤토리 아이콘은 별도 필수다.
- Def 파일은 `Apparel_<ItemName>.xml`을 기본으로 하고, Defs와 Textures 경로는 `<Category>/<Set>` 구조를 대응시킨다.
- 예시: `Defs/Apparel/Modern/Office/Apparel_OfficeBlouse01.xml`, `Textures/Apparel/Modern/Office/OfficeBlouse01.png`, `OfficeBlouse01_east.png`, `OfficeBlouse01_Female_north.png`.
- 별도 구도의 아이콘 파일을 둘 경우에는 `graphicData.texPath`가 실제 아이콘 경로를 명시적으로 가리켜야 한다. 기존 패턴에 없는 `_Icon` 접미사나 자동 탐색 동작을 임의로 가정하지 않는다.
- 아이콘·방향·체형별 PNG도 각각 가로·세로 192px 제한을 지킨다.
- 파일명 stem, 접미사, 대소문자 및 XML 경로가 모두 일치하는지 검사한다. 파일이 존재한다는 사실만으로 게임에서 자동 연결된다고 가정하지 않는다.

### 제작 완료 체크

- [ ] 모든 의상 아이템에 인벤토리 아이콘이 있다.
- [ ] `graphicData.texPath`와 `apparel.wornGraphicPath`의 실제 경로를 확인했다.
- [ ] 아이콘 및 방향별 파일이 같은 아이템 stem 규칙을 따른다.
- [ ] 필요한 체형별 접미사와 파일이 실제 지원 대상과 일치한다.
- [ ] 아이콘을 포함한 모든 PNG의 가로·세로가 각각 192px 이하다.
