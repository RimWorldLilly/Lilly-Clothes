# AI_WORK_GUIDE.md — Lilly-Clothes

> 작업을 시작할 때 이 저장소의 README.md 전체를 먼저 읽는다. 이어서 [RimWorldModBase 공통 개발 규칙](https://github.com/RimWorldLilly/RimWorldModBase/blob/master/README.MD)을 확인하고, 현재 작업에 해당하는 SKILL.md를 직접 읽는다.
>
> AI 환경이 .agents/skills/를 자동으로 탐색·로드한다고 가정하지 않는다. 자동 로드가 확인되지 않으면 해당 스킬 파일을 직접 연다.

이 문서는 Lilly-Clothes 프로젝트 고유의 정보만 관리한다. 공통 RimWorld 개발·빌드·버전·문서 규칙을 복사하지 말고 RimWorldModBase의 README.MD와 작업별 스킬을 기준으로 한다.

## 단일 기준표 — 의상 아트 규칙의 최우선 기준

아래 표는 현재 의상 제작·검수 기준이다. 정량 판정은 `tools/review_tool.py`의 `audit_item` 구현을 그대로 따른다.

| 항목 | 확정 기준 | 적용·검증 |
|---|---|---|
| 일반 의상 체형·파일명 | `Thin`만 지원. `<Item>_Thin_<direction>.png`; 헤드웨어는 체형 접미사 없음 | 새로운 체형 변형은 사용자 승인 후 별도 확장 |
| 출력 캔버스 | 의상 방향 PNG와 인벤토리 아이콘 모두 정확히 **256×256px** | 늘어난 캔버스나 다른 크기 사용 금지 |
| 비율 | 머리·가슴·배의 **3등신 치비 비율** | 현실 인체 비율로 바꾸지 않음 |
| 팔·소매 | 기본은 팔 구멍·쇄골선·팔 부분 생략. **긴팔일 때만** 소매 팔 부분을 그림 | 남·북·동 방향에서 소매 길이·형태 일치 |
| 헤드웨어 | `FullHead` + RimWorld 기본 `Overhead` | `UpperHead` 사용 금지 |
| 일반 의상 부위 그룹 | `LillyClothes_ClothingBase`의 `bodyPartGroups` 상속 | 벨트·브로치 등 좁은 부위 장식품만 `Inherit="False"`로 전체 재정의 |
| 윗단 | 권장 y96~104; y88~95는 목 장식인 경우 메모; y88 미만 또는 y112 초과 자동 실패 | audit_item 알파 경계 상자 기준 |
| 밑단 | 권장 y200~248(미니 200~216·보통 224~232·롱 240~248); y192 미만 또는 y252 초과 자동 실패 | 권장 구간과 자동 실패 경계를 구분 |
| 본체 폭 | south/north 100~112px 정상; 113~128px 메모; 100px 미만 또는 128px 초과 자동 실패 | south/north 중심 x128±8 |
| 측면 각도 | `Naked_Thin_east.png` 기준 **12.1° 시계 방향** | 사용자 결정값으로 고정 |
| 개별 프리뷰 | `docs/previews/clothing/<Item>.png`, **576×576px** | 옛 `docs/previews/<Item>.png` 576×288 형식 폐기 |
| 승인·커밋 | 침묵은 승인 아님. 명시적 통과만 등록하며 커밋 시점은 사용자 결정 | 사용자 확인 없이 통과 등록·기본 브랜치 반영 금지 |
| 문서 동기화 | Def·지원 범위·레이어·의존성·사용 방식 변경 시 한국어·영어 README와 가이드를 함께 갱신 | 아트 기준 변경 시 이 스킬도 갱신 |
| 수치 기준의 출처 | `tools/review_tool.py`의 `audit_item`만 사용 | 스킬·README에서 별도의 수치 판정을 만들지 않음 |


## 1. 프로젝트 개요

| 항목 | 값 |
|---|---|
| 프로젝트 | Lilly-Clothes |
| GitHub | https://github.com/RimWorldLilly/Lilly-Clothes |
| 기본 브랜치 | main |
| 대상 게임 | RimWorld 1.7 |
| 개발 방향 | 현대 여성 의상 및 외형 꾸미기 |
| 초기 구현 방향 | XML Def + 이미지 텍스처 및 필요한 C# Harmony 패치 |
| C# / Harmony | 기본 몸체 렌더링 숨김 Harmony 패치 구현, .NET SDK 10 프로젝트 사용 |
| PackageId | Lilly.Clothes |
| 상태 | 추상 ThingDef·HairDef·의류 Def·전용 작업대 및 렌더링 패치 구현 단계 |

### PackageId 및 기존 모드 분리

사용자가 확정한 식별자:
- 이 저장소 Lilly-Clothes: Lilly.Clothes
- 기존 저장소 LillyDress: Lilly.Dress

기존 LillyDress의 About/About.xml은 Lilly.Dress로 변경한다. 두 모드가 동일한 PackageId를 사용하지 않도록 한다.

## 2. 확정된 사용자 요구사항

1. RimWorld 1.7용 현대 여성 의상 모드를 제작한다.
2. 저장소 내부 `docs/body-reference/`의 `Naked_Thin_south.png`, `Naked_Thin_north.png`, `Naked_Thin_east.png`를 일반 의상 정렬 기준으로 사용한다.
3. `docs/body-reference/Naked_Thin_*` 기준 PNG에서 기준점과 위치를 확인한 뒤 의상 텍스처를 정렬한다. 출력 캔버스는 256×256px로 고정한다.
4. 모드의 목적은 외형 꾸미기다. 성능·전투 밸런스 보너스를 부여하지 않는다.
5. 자체 ApparelLayerDef ID를 사용한다.
6. 의상 방향 PNG와 인벤토리 아이콘은 256×256px 고정이다.
7. 일반 의상은 `Thin` 체형만 지원하고 `<Item>_Thin_<direction>.png` 파일명을 사용한다. 모자·헤드웨어는 체형 접미사 없이 방향별 그래픽만 제작한다.

현재 확정·구현된 기본값은 다음과 같다.

- 일반 의상은 `Thin` 체형만 지원하며 착용 텍스처는 `<Item>_Thin_south/north/east.png`를 사용한다. 헤드웨어는 체형 접미사 없이 방향별 파일을 사용한다.
- 방향별 착용 텍스처와 인벤토리 아이콘은 각각 256×256px 고정이다.
- 헤드웨어 공통 커버리지는 `FullHead`, 마지막 레이어는 RimWorld 기본 `Overhead`다.
- 일반 의상은 `LillyClothes_ClothingBase`의 `bodyPartGroups`와 전용 레이어를 상속한다. 의도적으로 좁은 부위만 덮는 장식품 등 예외만 `Inherit="False"`로 전체 재정의한다.
- 공통 제작 기본값은 `Defs/Apparel/Apparel_Base.xml`을 따른다. 현재 `costList` Cloth 1, `MaxHitPoints` 10000, `WorkToMake` 1000, `Mass` 0.5이며 자동 제작법은 `LillyClothes_TailoringBench`를 사용하고 재료 색상 전달은 끈다.
- 기본 몸체 렌더링 숨김은 기존 Harmony 패치가 담당하며 C# 프로젝트는 .NET SDK 10을 사용한다. XML/Def·텍스처 변경만으로 가능한 일에 불필요한 C#을 추가하지 않는다.
- 개별 아이템의 디자인·분류·레이어·필수 값은 실제 Def와 사용자 지시를 확인한다. 기본값을 바꾸는 아이템별 예외는 이유를 명시한다.

이 기준을 미확정 항목으로 되돌리지 않는다. 새로운 체형·방향·장비 유형·레이어·획득 방식 등 범위가 실제로 확장될 때만 근거를 조사하고 가이드·README·해당 스킬을 함께 갱신한다.

## 3. 참고 텍스처 및 아트 제작 규칙

일반 의상 정렬 기준은 이 저장소의 `docs/body-reference/` 폴더다.

- 남쪽: `docs/body-reference/Naked_Thin_south.png`
- 북쪽: `docs/body-reference/Naked_Thin_north.png`
- 동쪽: `docs/body-reference/Naked_Thin_east.png`
- 동쪽 보조 작업 캔버스: `docs/body-reference/Naked_Thin_east_rf.png`
- 헤드웨어 합성 기준: 방향별 `docs/body-reference/Matriarch_*.png`

의상 이미지 생성 또는 편집 전에는 [rimworld-apparel-art 스킬](.agents/skills/rimworld-apparel-art/SKILL.md)을 읽는다. 실제 헤어스타일 이미지 제작 전에는 [rimworld-hairstyle-art 스킬](.agents/skills/rimworld-hairstyle-art/SKILL.md)을 읽는다.

- 기준 PNG의 파일명, 픽셀 크기, 알파 채널, 투명 영역과 방향을 확인한다.
- 원본 머리·몸체 이미지는 수정하지 않는다. 기준 몸체를 새 모드의 의상 텍스처에 합쳐 넣지 않는다.
- 의상은 투명 배경의 착용 오버레이로 제작하고, 기준 PNG와 합성하여 정렬을 확인한다.
- 의상 방향 PNG와 인벤토리 아이콘은 각각 256×256px 고정이다. 여러 방향을 합친 아틀라스는 만들지 않는다.
- 픽셀 아트의 선명한 경계와 원본 픽셀 밀도를 유지한다. 부드러운 리사이즈·안티앨리어싱·흐림을 임의로 적용하지 않는다.
- 일반 의상은 Thin 체형만 지원한다. 다른 체형에서의 렌더링 결과를 확인하지 않은 상태로 설명하거나 추정하지 않는다.
- 정면·후면·측면 및 게임의 실제 회전 방향을 확인한다. 방향 접미사는 RimWorld 1.7 그래픽 로딩 규칙과 실제 Def에 맞춘다.
- 기준 자료에 접근하지 못하면 이를 명시하고, 정확한 텍스처 제작이 완료된 것처럼 보고하지 않는다.


## 4. 프로젝트 파일과 구조

- 공통 의상 Def: `Defs/Apparel/Apparel_Base.xml`
- 의상 레이어 Def: `Defs/Apparel/Apparel_Layers.xml`
- 의상별 Def: `Defs/Apparel/`
- 의상 텍스처: `Textures/Apparel/`
- 기준 몸체·머리 이미지: `docs/body-reference/`
- 헤어 공통 Def: `Defs/Hair/Hair_Base.xml`
- 구체 HairDef: `Defs/Hair/<Group>/Hair_<Name>.xml`
- 헤어 텍스처: `Textures/Hair/<Group>/<Name>/`
- 전용 재봉 작업대 Def: `Defs/Buildings/Building_LillyClothes.xml`
- 작업대 WorkGiver 연결: `Patches/WorkGivers/DoBillsMakeApparel.xml`
- 한국어·영어 번역: `Languages/Korean/`, `Languages/English/`
- 기본 몸체 렌더링 숨김 Harmony 패치: `Source/Patches/PawnRenderNodeWorkerBodyPatch.cs`
- 공통 의상 설정은 필수 의존성 `Lilly.Framework`의 `EquipmentSettingsPresetHostBase`, `EquipmentPresetLibrary`, `EquipmentSettingsWindow`를 사용한다. 이전 프리셋·대상 할당·공유 템플릿은 `LillyClothesFrameworkPresetMigration`에서 첫 실행 시 일회 이관한다.
- 로컬 빌드에는 Mods 폴더에서 이 저장소와 나란한 `Lilly-Framework/Assemblies/Lilly.Framework.dll`이 필요하고, GitHub Actions는 Framework 저장소를 `.build/Lilly-Framework`로 체크아웃한다.
- 콘텐츠 추가·수정 이력은 `CHANGELOG.txt`에서 관리한다. 이 절에는 날짜별 아이템 이름 목록이나 누적 개수를 복제하지 않는다.
- 게임 내 착용 및 Bills UI 테스트는 별도 검증 단계이며, 실행하지 않은 테스트는 완료로 표시하지 않는다.
## 5. ThingDef 및 HairDef 상속 구조

- `LillyClothes_EquipmentBase`는 `ApparelMakeableBase`를 부모로 하는 모든 의류형 장비의 공통 추상 Def다. 실제 `Defs/Apparel/Apparel_Base.xml`의 `costList`는 Cloth 1이며, `MaxHitPoints` 10000, `WorkToMake` 1000, `Mass` 0.5, `graphicClass` `Graphic_Multi`를 공통 설정한다. 전투·이동·환경 성능 보너스는 추가하지 않는다.
- 공통 색상/렌더링도 이 부모 Def에서 관리한다. `recipeMaker.useIngredientsForColor=false`를 지정해 Stuff 요구사항은 유지하면서 재료 색상이 제작 결과에 전달되지 않도록 한다. RimWorld 1.7의 `RecipeMakerProperties.useIngredientsForColor` 기본값은 true이며 `RecipeDefGenerator`가 자동 생성 `RecipeDef`로 값을 복사하므로, `UpdateImpliedRecipes`에서도 해당 값을 동기화한다.
- `CompColorable`은 Stuff 색상 전달을 막는 기능이 아니라 아이템의 수동 색상 변경을 제공하는 별도 컴포넌트다. 모드 옵션 `RemoveCompColorable`은 기본 true이며, 활성화되면 `LillyClothesApparelSettingsApplier`가 원본 `ThingDef.comps` 목록을 복원한 뒤 `CompColorable`만 제거한다. 비활성화하면 원래 컴포넌트 목록을 그대로 유지한다. 다른 컴포넌트를 보존해야 하므로 `comps Inherit="False"`로 전체 목록을 비우지 않는다. 옵션은 새 아이템에 즉시 적용되고, 기존 아이템은 세이브를 다시 불러올 때 현재 Def의 컴포넌트 구성으로 초기화된다.
- `ColorGenerator_Options`의 단일 선택지는 RGBA(1,1,1,1)로 고정하고 `graphicData`는 `Graphic_Multi`, `Cutout`, 흰색 `color`를 공통 설정한다. 이 설정은 완성형 PNG에 추가 그래픽 틴트가 적용되지 않게 한다. 구체 Def에서 중복 작성하거나 다른 색으로 재정의하지 않는다.
- **공통 항목은 하위 Def에 작성하지 않는다.** costStuffCount, stuffCategories, statBases(MaxHitPoints·WorkToMake·Mass), graphicClass·shaderType·graphicData color, colorGenerator, comps의 공통 색상 컴포넌트, recipeMaker, bodyPartGroups, layers, shellRenderedBehindHead, description(의상은 ClothingBase, 헤드웨어는 HeadwearBase의 공통 설명)은 베이스(EquipmentBase/ClothingBase/HeadwearBase/HairBase)에서만 관리한다. 구체 Def에는 defName, label, texPath, apparel/wornGraphicPath만 쓴다. 아이템별로 정말 다른 값이 필요할 때만 예외로 재정의하고 그 이유를 남긴다.
- RimWorld 1.7은 `ThingDef.recipeMaker`에서 `Make_<defName>` 형식의 제작법을 자동 생성한다. 공통 Def의 `recipeMaker.recipeUsers Inherit="False"`는 `LillyClothes_TailoringBench`만 지정하므로 의상과 헤드웨어의 자동 제작법은 모두 전용 작업대에만 표시된다. 새 의상을 추가할 때 별도 RecipeDef를 중복 작성하지 말고 이 상속을 유지한다.
- `LillyClothes_HeadwearBase`는 `LillyClothes_EquipmentBase`를 상속한다. 기본 적용 부위는 머리 전체인 `FullHead`, 레이어는 `Overhead`다.
- `LillyClothes_ClothingBase`는 `LillyClothes_EquipmentBase`를 상속한다. 머리부터 발까지 기본 인체 전체를 덮는 `bodyPartGroups`와 `LillyClothes_Layer_Outer`를 제공한다. RimWorld 1.7 Core의 유효한 인체 그룹(`FullHead`, `Neck`, `Torso`, `Shoulders`, `Arms`, `Hands`, `LeftHand`, `RightHand`, `Waist`, `Legs`, `Feet`)만 사용하며, 존재가 확인되지 않은 `MiddleFingers`는 사용하지 않는다. 개별 아이템에서 별도 부위 목록을 추가할 경우 XML 상속 규칙상 부모 목록에 항목이 추가될 수 있으므로 의도적인 전체 재정의가 필요하면 `Inherit="False"`를 명시한다.
- `LillyClothes_HairBase`는 `HairDef`를 부모로 하는 실제 헤어스타일 전용 추상 Def다. RimWorld 1.7의 `HairDef`는 `StyleItemDef` 계층이며 `ThingDef` 또는 `Apparel`이 아니다. 공통 `styleGender` 기본값은 `Any`다. 구체 Def는 `Defs/Hair/<Group>/Hair_<Name>.xml`, 텍스처는 `Textures/Hair/<Group>/<Name>/`, 번역은 `Languages/<언어>/DefInjected/HairDef/`에 둔다. 방향 파일·`texPath`·아이콘 규칙은 `.agents/skills/rimworld-hairstyle-art/SKILL.md`를 따른다. 헤어 길이는 가슴 길이가 기본이며, 머리카락만 찍힌 사진은 짧아도 제작한다.
- 구체 의상은 위 두 의류 범주 중 하나를 상속한다. 추상 Def에 아이템별 이름, 아이콘, 착용 그래픽 경로, 재료 또는 제작 작업량을 임의로 넣지 않는다.
- RimWorld 1.7의 `ApparelGraphicRecordGetter.TryGetGraphicApparel`은 마지막 착용 레이어가 실제 `Overhead` 또는 `EyeCover` Def와 동일한 경우 체형 접미사를 추가하지 않는다. 따라서 머리 장식품은 방향별 텍스처만 사용하도록 `Overhead`를 유지한다.
- 일반 의류는 `LillyClothes_Layer_Outer`를 기본 사용한다. 상의·하의·전신 의류 간 동시 착용 조합은 개별 Def와 추가 레이어를 설계할 때 결정하고 게임에서 확인한다.

## 실제 헤어스타일 제작 규칙

- 실제 헤어스타일은 `HairDef` / `StyleItemDef` 계층만 사용한다. 착용형 머리 장식품은 기존 `LillyClothes_HeadwearBase`를 사용한다.
- 공통 부모는 `LillyClothes_HairBase`이며 파일은 `Defs/Hair/Hair_Base.xml`이다.
- 구체 Def·텍스처 파일명, texPath, 방향 접미사, 아이콘 규칙은 [rimworld-hairstyle-art 스킬](.agents/skills/rimworld-hairstyle-art/SKILL.md)을 단일 기준으로 삼는다.
- 헤어와 의류 모두 `Graphic_Multi`의 북·동·남·서 네 슬롯을 사용한다. `_north`, `_east`, `_south`를 기본 자산으로 두며, 서쪽이 비대칭이면 `_west`를 별도 제작하고 그렇지 않으면 동쪽 텍스처의 자동 반전을 사용할 수 있다.
- HairDef의 `texPath`는 그대로 사용되며 Apparel 체형 접미사가 붙지 않는다. 기본 스타일 아이콘은 `texPath + "_south"`이므로 별도 `iconPath`가 없으면 남쪽 파일이 필요하다.
- 기본 그래픽은 `CutoutHair` 셰이더와 Pawn 헤어 색상을 사용한다. `styleGender`는 성별 제한이 아닌 선택 가중치에 영향을 주고, `styleTags`는 연령 필터 및 스타일 선택에 영향을 줄 수 있으므로 검증된 태그만 사용한다.
- 헤어스타일에는 의상 해상도 규칙, `_Thin` 접미사, Apparel 레이어, 제작 작업대, recipeMaker를 적용하지 않는다. 캔버스는 RimWorld Core 헤어 텍스처와 게임 렌더링을 비교해 정한다.
- 구체 HairDef와 방향별 텍스처는 `Defs/Hair/<Group>/` 및 `Textures/Hair/<Group>/<Name>/`에 둔다. 헤어 길이는 가슴 길이가 기본이며, 머리카락만 찍힌 사진은 짧아도 제작한다.

## 6. 의상 레이어 및 게임 밸런스 정책

### 6.1 외형 꾸미기 목적

이 모드는 외형 꾸미기가 목적이다. 의상을 입었다는 이유로 폰의 전투력·생산력·이동력·생존력이 올라가서는 안 된다.

- 내구도(MaxHitPoints 등 실제 1.7에서 확인한 내구도 필드)와 아이템 생성·취급에 필수적인 값만 설정한다.
- 이동 속도, 작업 속도, 운반량, 조작 능력, 방어력, 보온·단열, 독성 환경 저항, 진공 저항, 면역, 기분 등 성능을 높이는 스탯·컴프·능력치를 추가하지 않는다.
- 기본 게임의 값이 적용되는 속성은 불필요하게 덮어쓰지 않는다.
- 기존 LillyDress의 치트 성능 스탯을 복사하거나 상속하지 않는다.
- 아이템의 mass, market value, stuff 및 recipe 등 게임에서 아이템을 정의·획득하는 데 필요한 속성은 실제 1.7 기준을 확인해 필요한 만큼만 설정한다. 이 값도 임의의 성능 보너스로 사용하지 않는다.

### 6.2 자체 착용 레이어

- 의상은 이 모드 전용 ApparelLayerDef ID를 사용한다. Def 이름은 프로젝트 고유 접두사 LillyClothes_로 관리한다.
- 일반 의류는 바닐라·다른 모드의 일반 레이어 ID를 직접 재사용하지 않고 프로젝트 전용 레이어를 사용한다. 단, 모자·머리 장식품은 RimWorld 1.7의 체형 접미사 생략 동작을 위해 기본 `Overhead` 레이어를 예외적으로 사용한다.
- 서로 함께 착용해야 하는 의류 종류는 별도의 프로젝트 레이어로 구분하고, 같은 슬롯에서 동시에 착용할 수 없어야 하는 의류는 의도에 맞게 같은 레이어를 사용한다.
- 하나의 의상마다 무조건 별도 레이어를 만들지는 않는다. 조합 가능한 의상 슬롯 기준으로 분류한다.
- 실제 Def 경로, 상속 구조, drawOrder 및 RimWorld 1.7의 레이어 정렬 방식은 게임 데이터와 검증된 XML에서 확인한다. 조사 없이 XML 필드나 순서를 추측하지 않는다.
- 기존 의상 및 다른 모드와 함께 착용하는 테스트로 레이어 충돌과 그리기 순서를 검증한다.

## 7. 구현 원칙

- 가능한 한 XML Def와 텍스처만으로 구현한다. 필요한 기능이 XML만으로 가능한지 RimWorld 1.7의 실제 Def와 기존 동작을 확인한다.
- ThingDef의 부모, apparel 설정, 착용 부위 그룹, 자체 레이어, 그래픽 경로, 내구도, 필수 아이템 값, 제작법 및 재료는 실제 1.7 기준 예제와 참조를 조사한 다음 작성한다.
- 최종 의상 PNG 해상도는 방향 256px, 아이콘 256px 기본이다 (14절 참조).
- 필드나 Def 이름을 기억에 의존해 추측하지 않는다.
- 모든 의상은 서로 구분되는 고유 defName과 텍스처 경로를 사용한다.
- `ThingDef`의 `defName`은 숫자로 끝나면 안 된다. 번호가 필요한 변형은 `...2Variant`처럼 숫자 뒤에 영문 접미사를 붙인다. Def 식별자를 수정하더라도 기존 텍스처 경로와 파일명은 별도로 유지할 수 있다.
- 원본 참고 모드의 Def, 텍스처 또는 설명을 무단으로 그대로 복사하지 않는다. 재사용이 필요하면 원본 파일, 라이선스, 저작권 및 사용자 의도를 확인한다.
- C#이 필요해지는 경우에만 공통 RimWorld 개발·빌드 스킬과 Build.bat / GitHub Actions 규칙을 추가 적용한다. XML·텍스처만 사용하는 동안 C# 전용 구성을 억지로 만들지 않는다.

## 제작 연구·기술 요구사항 기본 정책

- 외형 꾸미기용 의상은 기본적으로 연구 선행 조건과 제작 기술 레벨 제한을 두지 않는다.
- 구체 ThingDef에 `<recipeMaker>`를 추가할 때도 `<researchPrerequisite>` 및 `<skillRequirements>`를 임의로 설정하지 않는다. 기본 정책은 연구·기술 제한 없는 제작이다.
- 사용자가 특정 의상에 연구 또는 제작 기술 제한을 명시적으로 요청한 경우에만 해당 제한을 추가한다.
- 제작법 자체, 작업대, 재료, 작업량 등은 아이템 획득 방식이 확정되고 RimWorld 1.7 구조를 확인한 뒤 필요한 항목만 설정한다. 제작 제한을 추가하지 않는다고 해서 제작법 자체를 자동으로 제거하거나 임의의 획득 방식을 만들지 않는다.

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
- [ ] 실제 헤어스타일 작업이면 rimworld-hairstyle-art SKILL.md를 읽고 파일명·방향·아이콘 규칙을 적용했다.
- [ ] 수정 대상 파일과 관련 Def·텍스처·경로를 실제로 확인했다.
- [ ] 참조 체형의 PNG 크기와 정렬 정보를 확인했다.
- [ ] 미확인 사항을 확정 사실로 기록하지 않았다.
- [ ] 사용자 확정 디자인과 콘텐츠 범위를 유지했다.
- [ ] 일반 의상은 Thin 체형만 지원하며, 다른 체형의 렌더링 결과를 추정하지 않는다.
- [ ] 모자·헤드기어는 방향별 그래픽만 제작하고 체형·성별 변형을 중복 생성하지 않는다.
- [ ] 최종 의상 PNG가 방향 256px, 아이콘 256px 기본 규격이다.
- [ ] 자체 ApparelLayerDef ID를 사용하고 겹쳐 입기 및 그리기 순서를 확인했다.
- [ ] 내구도·필수 아이템 값 외에 성능 보너스를 추가하지 않았다.
- [ ] 검증하지 않은 결과를 완료 처리하지 않았다.


## 아이콘 및 파일명 규칙

모든 의상 아이템은 게임 인벤토리에서 표시될 아이콘을 반드시 가져야 한다. 폰에 입혀지는 그래픽만 있고 아이콘이 없는 상태는 완료로 보지 않는다.

- 기본 아이콘 파일은 `<ItemName>.png`이며, `graphicData.texPath`가 이 기본 파일을 참조한다.
- 착용 그래픽은 `apparel.wornGraphicPath`로 연결한다. 기존 LillyDress의 대표 Def에서는 `graphicData.texPath`와 `wornGraphicPath`가 같은 파일명 stem을 사용한다.
- 방향별 착용 파일은 `<ItemName>_east.png`, `<ItemName>_north.png`, `<ItemName>_south.png` 패턴을 사용한다.
- 일반 의상은 현재 `Thin`만 지원하고 `<ItemName>_Thin_<Direction>.png` 형식으로 만든다. 다른 체형 지원은 사용자가 범위를 확장한 뒤 별도 검증한다.
- 모자·헤드기어 등 머리 장식품은 성별·체형별 파일을 만들지 않고 `_east`, `_north`, `_south` 방향별 그래픽만 준비한다. 기본 `<ItemName>.png` 인벤토리 아이콘은 별도 필수다.
- Def 파일은 `Apparel_<ItemName>.xml`을 기본으로 하고, Defs와 Textures 경로는 `<Category>/<Set>` 구조를 대응시킨다.
- 예시: `Defs/Apparel/Modern/Office/Apparel_OfficeBlouse01.xml`, `Textures/Apparel/Modern/Office/OfficeBlouse01.png`, `OfficeBlouse01_east.png`, `OfficeBlouse01_Thin_north.png`.
- 별도 구도의 아이콘 파일을 둘 경우에는 `graphicData.texPath`가 실제 아이콘 경로를 명시적으로 가리켜야 한다. 기존 패턴에 없는 `_Icon` 접미사나 자동 탐색 동작을 임의로 가정하지 않는다.
- 아이콘·방향·체형별 PNG도 방향 256px, 아이콘 256px 기본 규격을 지킨다.
- 파일명 stem, 접미사, 대소문자 및 XML 경로가 모두 일치하는지 검사한다. 파일이 존재한다는 사실만으로 게임에서 자동 연결된다고 가정하지 않는다.

### 제작 완료 체크

- [ ] 모든 의상 아이템에 인벤토리 아이콘이 있다.
- [ ] `graphicData.texPath`와 `apparel.wornGraphicPath`의 실제 경로를 확인했다.
- [ ] 아이콘 및 방향별 파일이 같은 아이템 stem 규칙을 따른다.
- [ ] 필요한 체형별 접미사와 파일이 실제 지원 대상과 일치한다.
- [ ] 아이콘을 포함한 모든 PNG가 방향 256px, 아이콘 256px 기본 규격이다.


## 11. 이미지 생성 수 최소화 규칙

의상 제작은 **최초 샘플 이미지 1장만 생성한 다음 즉시 실제 게임용 의상 PNG 제작**으로 진행한다. 헤어스타일도 전용 아트 스킬에 따라 불필요한 후보·컨셉 이미지를 만들지 않고 필요한 샘플 1장 후 실제 방향별 PNG로 진행한다. 사용자가 여러 시안을 명시적으로 요구하지 않는 한 후보 이미지, 컨셉 보드, 색상별 변형, 각도별 컨셉 그림, 장식용 이미지 및 반복 중간 렌더를 만들지 않는다. 샘플을 확인한 뒤 반복적인 컨셉 이미지 단계를 두지 말고, 해당 디자인을 기준으로 인벤토리 아이콘과 필요한 방향·체형별 착용 PNG를 바로 제작한다. 정렬 확인은 기준 몸체와 기존 PNG를 합성해 수행하고, 검사용 합성 이미지는 배포하지 않는다. 추가 이미지 생성 대신 기존 게임용 PNG를 직접 수정하며, 새 이미지 생성은 사용자가 구체적으로 재시안을 요청한 경우에만 허용한다. 상세 절차는 [의상 아트 제작 스킬](.agents/skills/rimworld-apparel-art/SKILL.md)을 따른다.


## 의상 비율·측면 정렬·소매 규칙

### 체형 비율과 기본 표현

- 의상 기준 몸체는 `docs/body-reference/Naked_Thin_south.png`, `Naked_Thin_north.png`, `Naked_Thin_east.png`다. 머리 합성에는 `Female_Average_Normal_*` 머리 기준 이미지를 사용할 수 있으나, 이는 여성 체형 의상을 뜻하지 않는다. 의상 체형은 `Thin`이다.
- 폰 비율은 머리·가슴·배의 3등신 치비 비율로 본다.
- 기본 의상은 팔 구멍, 쇄골선, 팔 자체를 따로 그리지 않는다. 소매의 팔 부분은 기본적으로 생략한다. 긴팔 디자인인 경우에만 소매 팔 부분을 그리며, 정면·후면·측면 모두 길이와 형태가 일관되어야 한다.
- 가슴만 따로 튀어나오게 하지 않는다. 상체는 짧고 두꺼운 몸통 덩어리를 덮는 한 덩어리로 읽혀야 한다. 자연스러운 비율이 수치 덮임률보다 우선한다.
- 정면·후면·측면의 리본, 레이스, 칼라, 소매, 밑단과 장식 위치는 디자인 의도에 맞게 서로 대응시킨다. 치마는 직선 A라인을 기본으로 하고 측면 앞단을 강제로 올리지 않는다.

### 측면(east) 몸체 각도

- 기준 이미지는 `docs/body-reference/Naked_Thin_east.png`다. 원본 알파 마스크(알파 128 초과)의 행별 중심선을 추출하고 선형 회귀해 수직축 기준 기울기를 측정한 값은 약 **12.1° 시계 방향**이다.
- `Naked_Thin_east_rf.png`는 작업 중 바르게 세운 몸통 위에 옷을 그릴 때 사용할 수 있는 보조 기준이다. 최종 합성·검수는 실제 기울어진 `Naked_Thin_east.png`를 기준으로 한다. 좌우 반전으로 앞·뒤가 바뀌지 않게 확인한다.
- 완성된 옷을 통째로 회전시키는 데 그치지 말고 어깨·허리·골반·옷자락·솔기·주름의 흐름도 몸체 자세에 맞춘다.

### 개별 프리뷰와 승인

- 개별 의상 프리뷰는 `docs/previews/clothing/<Item>.png`에 저장하며 규격은 **576×576px**다. 헤드웨어와 헤어는 각각 `docs/previews/headwear/`와 `docs/previews/hair/`를 사용한다.
- 프리뷰가 만들어졌거나 사용자가 수정 의견을 주지 않았다는 사실만으로 통과·승인된 것으로 간주하지 않는다.
- 통과 등록과 정렬 예외 등록은 사용자가 명시적으로 통과시킨 항목만 한다. 커밋 시점은 사용자가 정한다.

## 12. 전신 의상 및 머리 전체 커버리지 결정 (2026-12-24)

- `LillyClothes_HeadwearBase`는 `FullHead`와 `Overhead`를 사용한다. Overhead 전역 drawOrder는 변경하지 않는다.
- `LillyClothes_ClothingBase`는 머리부터 발까지 Core의 유효한 인체 BodyPartGroupDef 전체를 포함한다: `FullHead`, `Neck`, `Torso`, `Shoulders`, `Arms`, `Hands`, `LeftHand`, `RightHand`, `Waist`, `Legs`, `Feet`.
- `MiddleFingers`는 RimWorld 1.7 Core의 `BodyPartGroups.xml`에서 확인되지 않아 제거한다.
- 개별 의상 Def의 bodyPartGroups 자식 목록은 XML 상속 시 부모 목록에 추가되므로, 부모 커버리지를 줄이는 재정의가 필요하면 `Inherit="False"`를 명시해야 한다.


## 13. 의류 Def 프리셋 및 적용대상 설정 (2026-12-25)

### 적용 범위 및 구조

- 프리셋 편집 UI는 `Source/UI/ApparelPresetEditorWindow.cs`다. 기존 단일 공통 설정 UI `Source/UI/ApparelSettingsWindow.cs`는 호환을 위해 파일을 유지하지만 Mod Settings에서 새 프리셋 편집 창을 연다.
- 공통 설정의 적용 대상 선택은 Lilly Framework의 `EquipmentSettingsTabIds.TargetPicker` 탭에서 제공한다. 좌우 분할 UI를 Clothes 쪽에 별도로 구현하지 말고 Framework의 공통 탭 동작을 유지한다.
- 프리셋 모델과 목록·탭·공통 스탯 템플릿은 `Source/Settings/LillyClothesApparelPreset.cs` (또는 같은 namespace의 모델 파일) 및 `Source/LillyClothesSettings.cs`에 둔다. 프리셋 원본 복원과 Def 적용은 `Source/Generation/LillyClothesApparelSettingsApplier.cs`가 담당한다.
- 적용대상은 `ThingDef.apparel != null`이고 `ThingDef.modContentPack == LillyClothesMod.ContentPack`인 현재 Lilly-Clothes Def만 포함한다. 헤어스타일 `HairDef`, 타 모드의 의류 및 별도 복제 Def는 절대로 대상에 넣지 않는다.
- 이 기능은 기존 ThingDef를 직접 수정한다. 새로운 ThingDef를 생성하거나 DefName을 바꾸거나 의류를 복제하지 않는다. 복제 모드에서 쓰던 DefName 접두사는 이 UI에서 제외한다.
- 현재 의류별 프리셋 연결은 `PresetTargetAssignments`에 비기본 프리셋의 명시적 선택만 DefName/프리셋 ID로 저장한다. 연결이 없는 의류 및 신규 Lilly-Clothes apparel은 항상 현재 기본 프리셋을 적용한다. 기본 프리셋을 바꾸면 명시적 연결이 없는 모든 의류가 새 기본 프리셋을 따른다.
- 적용대상 탭의 체크 선택 상태는 각 `LillyClothesApparelPreset.ApplyTargetDefNames`에 저장하고 `ApplyTargetSelectionInitialized`로 초기화 여부를 구분한다. 사용자가 전체 해제한 빈 목록은 유효한 설정이며, 창을 다시 열 때 모든 항목으로 재초기화하면 안 된다. `CopyTabFields`, `ClonePreset`, `ClonePresetData`, `LillyClothesApparelPreset.ExposeData` 및 탭 템플릿 Save/Load에서 이 값을 반드시 보존한다.
- 기존 공유 제작·재료·스탯 옵션은 `PresetSystemInitialized`가 false인 최초 마이그레이션 때 기본 프리셋으로 한 번 이관한다. 이후에는 프리셋별 값만 적용하며 기존 글로벌 옵션을 다시 덮어쓰지 않는다.

### 프리셋 필드 및 적용 의미

- Preset metadata: 프리셋 이름과 설명을 저장하며 설명은 프리셋 목록 검색 조건에 포함한다. 프리셋 복제와 General 탭 복사에도 설명을 유지한다.
- General: 실제 의류 Def의 description 재정의, label 접미사 추가, stackLimit 설정. DefName 변경/접두사는 복제 전용이므로 지원하지 않는다.
- Stats: `statBases` / Lilly-Clothes StatFactor DefModExtension / `equippedStatOffsets`를 StatDef별 KeepOriginal / SetValue / RemoveOriginal로 설정한다. ClearOriginalStats가 켜지면 원본 Base/Factor/Offset을 모두 제거하고 각 열의 SetValue만 다시 적용한다.
- ThingCategory: 원본 ThingCategory 유지, 선택한 `ThingCategoryDef` 목록으로 교체, 또는 Lilly-Clothes 전용 카테고리 사용을 지원한다. 전용 카테고리는 `Defs/ThingCategoryDefs/LillyClothes_PresetCategory.xml`에서 vanilla `Apparel` 아래 `LillyClothes_PresetCategory`를 상위 분류로 두고, 하위에 `LillyClothes_PresetCategory_Clothing`(의류)과 `LillyClothes_PresetCategory_Accessory`(악세사리)를 둔다. 계층은 `물건 > 의류 > Lilly-Clothes > 의류/악세사리`다. ClothingBase/TopBase/BottomBase는 의류, HeadwearBase는 악세사리이며, ClothingBase 상속이지만 Layer_Belt인 옷 장식품은 개별 Def에서 `thingCategories Inherit="False"`로 악세사리를 지정한다. 런타임(FrameworkSettingsHost.ApplyTargets, ApparelSettingsApplier)은 상위 카테고리를 직접 붙이지 않고 레이어(Overhead/EyeCover/Layer_Belt=악세사리, 그 외=의류) 기준 하위 카테고리만 유지하며, 다른 모드 카테고리는 건드리지 않는다. `UseLillyClothesPresetCategory`가 활성화되면 선택 목록 교체보다 우선한다.
- Trade Tags: `ThingDef.tradeTags`를 원본 유지 후 선택 값 추가하거나, 선택 값으로 교체한다.
- Crafting Materials: `costList`, `costListForDifficulty`, `costStuffCount`, `stuffCategories`, `stuffCategorySummary`를 스냅샷/복원한다. 커스텀 고정 재료 목록이 빈 경우 고정 재료를 제거한다. Stuff 사용/수량/StuffCategory는 독립 선택한다.
- Crafting Options: `recipeMaker.productCount` 및 `workAmount`를 설정한다. 원본 recipeMaker가 없는 ThingDef에 새 제작법을 임의 생성하지 않는다.
- Recipe Worktables: `recipeMaker.recipeUsers`를 KeepOriginal / Add / Replace / None으로 설정한다. 기존 `DisabledRecipeApparelDefNames` 개별 레시피 제외는 별도 기능으로 유지하며 RecipeDef.recipeUsers와 작업대 캐시를 계속 갱신한다.
- Apparel Tags: `apparel.tags`를 유지+추가 또는 교체한다.
- Body Parts: `apparel.bodyPartGroups`를 선택 BodyPartGroupDef로 교체한다. 명시적으로 빈 목록을 고른 경우 빈 목록도 적용한다.
- Apparel Layers: `apparel.layers`를 유효 DefName 목록으로 교체한다. 유효한 ApparelLayerDef가 하나도 없으면 빈 레이어로 바꾸지 말고 원본 레이어를 유지한다.
- Custom Apparel Layers: 사용자 입력의 DefName·label·drawOrder를 설정에 저장하고, `LillyClothesCustomApparelLayerManager`가 게임 초기/적용 시점에 DefDatabase에 동적 등록한다. 기존 DefName 충돌 시 원본 Def를 수정하지 않고 등록을 거부한다. shortHash는 현재 DefDatabase에서 미사용 값을 찾아 할당한다. 설정에서 삭제한 런타임 Def는 현 세션의 DefDatabase에서 안전하게 제거하지 않으므로 실제 제거는 게임 재시작 후 반영된다.
- Layer drawOrder override: `LillyClothesApparelLayerDrawOrderExtension`에 대상 마지막 레이어와 drawOrder를 저장하고, `PawnApparelTrackerDrawOrderPatch`가 기존 정렬 후 안정 정렬을 적용한다. 전역 ApparelLayerDef.drawOrder는 바꾸지 않는다.

### 스냅샷·복원·적용 수명주기

- `LillyClothesApparelSettingsApplier.Apply`는 모드 소속 Apparel ThingDef 목록을 구하고, 각 Def의 최초 원본 상태를 `ApparelDefSnapshot`에 보관한다. 매 적용마다 먼저 원본 상태를 복원한 다음 해당 Def에 할당된 프리셋을 적용한다.
- 스냅샷은 label, description, stackLimit, tradeTags, thingCategories, apparel.tags, bodyPartGroups, layers, recipeUsers, costList 및 난이도 비용, Stuff 설정, comps, statBases, equippedStatOffsets, modExtensions의 Lilly-Clothes 사용자 확장, recipeMaker 수량·작업량을 보관한다.
- 적용 과정에서 원본 modExtensions 중 Lilly-Clothes의 StatFactor/레이어 정렬 확장만 별도 복제·교체하고, 다른 모드 확장은 보존한다. 컴포넌트 색상 설정은 CompColorable만 제거하고 나머지 comps를 보존한다.
- recipeMaker의 `useIngredientsForColor=false`는 원래 Lilly-Clothes 정책이므로 프리셋 적용 후에도 유지한다. 제작 재료와 색상 전달 제어는 분리한다.
- 레시피 갱신은 기존 `UpdateImpliedRecipes`에서 수행하고, 필터 재구성 후 `ResolveReferences()`와 작업대 `allRecipesCached` 무효화를 유지한다.
- Def 적용 로그는 `EnableGeneralLogs`가 켜진 경우에만 정상 Message를 출력한다. 오류 및 누락된 Def 참조 경고는 계속 기록한다.

### 프리셋 UI, 템플릿 및 백업

- 좌측 패널은 접이식 프리셋 분류와 프리셋 관리, 오른쪽은 현재 프리셋의 편집 탭이다. 탭 상태, 목록 선택, 검색, 스크롤 위치를 독립적으로 유지한다.
- 각 편집 탭의 저장/불러오기/복사/붙여넣기는 해당 탭 필드만 처리한다. 목록 템플릿은 목록 유형별로 분리하고 다른 유형에 붙여넣지 않는다.
- 공통 스탯 템플릿은 Base/Factor/Offset 모드 및 값과 ClearOriginalStats를 포함한다.
- 전체 백업 파일은 `Config/LillyClothes/`에 저장하며 `LillyClothesSettings` 전체를 직렬화한다. 복원은 기존 Settings 객체를 복사 갱신한 뒤 저장 및 현재 게임 Def 적용을 수행한다.
- 모드 옵션의 전체 레시피 등록 기능과 개별 레시피 등록 탭은 기존 동작을 보존한다. 프리셋 레시피 작업대와 개별 등록 제외 목록이 서로 덮어쓰지 않게 한다.

### 검증 시 주의

- 적용대상 탭에는 현재 `Lilly.Clothes` ContentPack 소유 ThingDef만 표시되는지 검사한다.
- 동일 Def에 프리셋 A → B → 기본 프리셋을 순서대로 적용해 A/B의 설정 값이 누적되지 않고 원본 값으로 정확히 복귀하는지 확인한다.
- Trade/Apparel Tags의 replace/add 모드, ThingCategory·BodyPartGroups·Layers 빈 목록 동작, RecipeUserMode 4종, Stuff 및 고정 재료 빈 목록, Stats 3모드, custom layer 충돌/shortHash, drawOrder 정렬을 확인한다.
- 백업 저장 후 설정을 변경하고 복원했을 때 프리셋, target assignments, 템플릿, layer definition 및 글로벌 모드 옵션이 모두 복원되는지 검사한다.
- 빌드 검증과 게임 내 UI/착용 테스트는 별도로 기록한다. 실제 게임에서 확인하지 않은 동작을 테스트 완료로 보고하지 않는다.

## 14. 의상 제작 진행·아트 규칙

### 진행 방식

- 한 번에 사진 하나에 해당하는 한 세트씩만 만든다 (2026-12-26 사용자 지시). 여러 세트를 병렬로 만들지 않는다.
- 큐(지시 대기·다시 만들기 대기)가 끝나면 미처리 사진(dress)도 하나씩 진행한다 (2026-12-26 사용자 지시).
- 하나 완료될 때마다 채팅에는 처리한 이름만 남긴다 (2026-12-26 사용자 지시).

- 원본 이미지 정리는 사용자가 지정한 입력 폴더 안에서만 수행한다. 기본 동작은 dry-run이며, 이름 변경·중복 제거·이동·삭제는 대상 목록과 예상 결과를 먼저 보여준다. 쓰기 작업은 명시적인 실행 지시가 있을 때만 수행하고, 삭제·덮어쓰기 전에는 저장소 밖 백업을 만든다. 개인 PC 절대 경로를 가이드에 고정하거나 사용자 확인 없이 원본·중복 파일을 삭제하지 않는다.
- 옷/모자/헤어를 만들 때마다 걸린 시간을 기록한다 (2026-12-26 사용자 지시). 제작 시작 시 `py -3 tools\review_tool.py --creation-start <이름>`, 완료 시 `py -3 tools\review_tool.py --creation-finish <이름>`을 실행하면 `tools/creation_times.json`에 기록되고 판정/편집창 상단에 제작 시간이 표시된다. 초를 직접 알면 `--record-creation-time <이름> <초>`로 기록한다. 다시 만들 때도 같은 방식으로 새 제작 시간으로 갱신한다.
- 프리뷰는 이미지 하나에 파일명 하나만 붙여 보여준다. 합본·파일명 목록만으로 보여주지 않는다.
- 사용자가 통과시킨 것은 다시 보여주지 않는다. 통과 후에는 텍스트로만 확인한다.
- 수정한 프리뷰는 채팅 캐시 문제 때문에 반드시 새 파일명(`-v2`, `-v3`, …)으로 보여준다. 다시 그리면 샘플도 다시 만든다: 개별 프리뷰, 워크샵 프리뷰 칸, About Preview 아이콘.
- 프리뷰가 없으면 없다고만 보고하지 말고 다시 만들어 넣는다.
- 실제 그림 제작 중 무관한 문서 정리로 작업 흐름을 끊지 않는다. 다만 Def 구조, 지원 체형·방향, 레이어, 의존성, 설치·사용 방식 또는 검증 기준이 바뀌면 AI_WORK_GUIDE.md와 README.ko.md/README.en.md를 같은 변경 작업에서 함께 갱신한다. 아트 규칙 변경이면 이 스킬도 동기화한다.
- 커밋 시점은 사용자가 정한다. 명시적 요청이 없으면 기본 브랜치에 커밋하거나 병합하지 않는다. 작업 브랜치의 변경 여부와 기본 브랜치 반영 여부를 구분해 보고한다.
- 수정 전후 비교용 `-before` 파일은 만들지 않는다. 백업이 필요하면 저장소 밖 작업 폴더에 둔다.
- 사용자가 직접 수정한 텍스처는 별도 지시 없이 덮어쓰거나 재편집하지 않는다. 수정본의 통과 등록은 사용자의 명시적 판단에 따른다.
- "다시해"는 손질이 아니라 원본 이미지를 재참조해 완전히 새로 만드는 것이다.

### Def·라벨

- Def `<label>`은 영어로 쓴다. 한국어는 `Languages/Korean/DefInjected/...`, 영어는 `Languages/English/DefInjected/...`에 넣는다. 다국어 번역이 없는 경우에도 라벨은 영어다.
- 공통 항목은 하위 Def에 중복 작성하지 않는다. 구체 의상 Def에는 `defName`, `label`, `graphicData.texPath`, `apparel.wornGraphicPath` 등 아이템 고유 경로·식별 필드만 둔다. 일반 의상은 공통 `bodyPartGroups`를 그대로 상속하며, 벨트·브로치·목 장식 등 덮는 부위가 제한된 예외만 `bodyPartGroups Inherit="False"`로 전체 재정의한다. 헤어 Def는 `defName`, `label`, `texPath`와 필요한 스타일 필드만 둔다.
- 캐릭터·브랜드명을 아이템 이름에 쓰지 않는다.

### 텍스처·비율

- 체형은 Thin 기준이다. 의상 파일은 `<Item>_Thin_south/north/east.png`, 헤드웨어는 체형 접미사 없이 방향 파일만, 헤어는 방향 파일만 쓴다. `Female`은 이 파일 규칙의 체형 이름이 아니다. 기존 체형 참조 파일은 지우지 않는다.
- 방향별 착용 PNG와 인벤토리 아이콘은 모두 **256×256px 고정**이다. 256×256보다 크거나 작은 신규 파일을 만들지 않는다. 긴 치마·트레인·장식 때문에 공간이 부족해도 캔버스 세로를 늘리지 말고 256×256 안에서 실루엣과 배치를 다시 설계한다. 기존에 이미 통과한 구형 파일을 이번 지시만으로 일괄 재작성하지는 않되, 신규·재제작 파일은 반드시 256×256으로 만든다. 픽셀 아트 경계는 선명하게 유지하고 부드러운 안티앨리어싱·흐림을 적용하지 않는다.
- 정량 수치와 자동 실패 조건은 15절 `audit_item` 표만 사용한다.
- 기본 형태는 머리·가슴·배의 3등신 치비 비율이다. 기본 의상은 팔 구멍·쇄골선·팔 자체를 그리지 않으며, 긴팔 디자인일 때만 소매의 팔 부분을 그린다.
- 가로로 늘려 비율을 깨지 않는다. 덮임률 숫자를 맞추려고 측면·정후면을 강제로 늘리지 않는다. 자연 비율이 먼저고 덮임률은 참고값이다.
- 가슴만 따로 튀어나오게 그리지 않는다. 상체는 몸통 덩어리를 덮는 한 덩어리로 그린다.
- 측면(east)은 짧고 두꺼운 몸통, 현실적인 허리 곡선이 없는 치비 실루엣이다. 몸체 참조 이미지에서 측정한 시계방향 약 12.1°를 고정 기울기로 사용한다.
- 측면 치마 앞단을 강제로 들어 올리지 않는다. 치마 길이·밑단·모서리는 정면과 맞추고, 모서리가 각지게 꺾이지 않게 한다.
- 기본 의상은 소매의 팔 부분을 생략한다. 긴팔 디자인인 경우에만 소매 팔 부분을 그리며, 그 길이·형태는 정면·후면·측면에서 일치해야 한다. 측면에만 팔을 추가하거나 길이를 늘리지 않는다.
- 사용자가 팔·소매 표현을 별도로 지정하면 요청한 형태를 반영한다. 별도 지시가 없으면 팔 부분이 없는 기본 규칙을 따른다.
- 측면 작업은 `docs/body-reference/Naked_Thin_east_rf.png`를 보조 캔버스로 쓸 수 있지만, 최종 각도·위치는 `Naked_Thin_east.png`의 약 12.1° 시계방향 기울기에 맞춰 검수한다. 좌우 반전으로 앞·뒤가 바뀌지 않았는지 확인한다.
- 정면·후면 폭은 좁게 유지한다. 가로로 넓게 부풀려 비율을 깨지 않는다.
- 목·머리가 옷에 묻히지 않게 한다. 칼라·후드·어깨 장식이 목과 머리를 삼키지 않도록 목둘레와 머리 아래 경계를 남긴다.
- 정면·후면·측면의 디자인 요소(리본, 레이스, 밑단, 장식 위치)는 서로 일치해야 한다. 한 방향에만 있는 요소를 만들지 않는다.
- 가슴만 따로 튀어나오게 그리지 않는다(위 비율 규칙과 동일). 상체는 몸통 덩어리를 덮는 한 덩어리로 그린다.
- 모자·후드가 머리 텍스처와 겹치면 별도 헤드웨어 아이템으로 분리한다.
- 모자·머리 장식 등 악세류는 모두 헤어 샘플을 참조해서 만든다 (2026-12-26 사용자 지시). 제작·수정·검증 시 방향에 맞는 `docs/body-reference/Matriarch_south.png`, `Matriarch_north.png`, `Matriarch_east.png`, `Matriarch_west.png`를 기준 헤어로 합성해 위치·크기·눈 가림·헤어 들어갈 공간을 확인한다. 헤어 샘플은 참조용이며 악세류 텍스처에 합쳐 넣지 않는다.
- 악세류 측면(east)은 의상처럼 몸통 기울기에 맞춰 무조건 Z축 회전(기울이기)할 필요가 없다 (2026-12-26 사용자 지시). 회전 여부와 각도는 고정 규칙으로 강제하지 않고, 헤어 샘플 위에서 가장 예뻐 보이는 모양·위치를 우선한다.
- 헤어 길이는 가슴 길이가 기본이며, 머리카락만 찍힌 사진은 짧아도 제작한다.
- 방향: south/north/east 3방향 기본. west는 게임(Graphic_Multi)이 east를 좌우 반전해 재사용하므로 만들지 않고, 좌우 비대칭이라 측면 특징이 뒤집히면 안 될 때만 별도 제작한다. north는 south 복사가 아니라 뒤통수 전체를 덮는 뒷면으로 따로 그린다. 한 방향을 완성하면 그걸 기준으로 다른 방향 특징 위치를 맞춘다.
- 기준 머리: average 머리형에 맞춘다(narrow는 게임이 자동 축소). 원본 사진은 머리 템플릿 위에 반투명으로 얹어 위치·크기를 맞춘 뒤 그린다. 정렬 기준은 bbox 중심이 아니라 머리 돔/얼굴 중심이다. 정수리 최고점·헤어라인이 방향 전환 시 튀지 않게 하고, east에서는 앞머리 돌출·귀 가림·뒤쪽 길이를 확인한다.
- 헤어 캔버스·해상도: 방향 파일 256×256px 정사각. 크게 그려 축소하고 단순 확대는 금지한다. Def에 drawSize·스케일을 넣지 않는다(스케일 없이 게임 표시 크기 맞음 확인, hairMeshSize 기본 1.5가 표시 크기를 정한다). 긴 헤어도 정사각 캔버스 안에 맞춘다. 세로로 긴 캔버스(256×320 등)는 정사각 헤어 메시(1.5×1.5)에 매핑되며 세로로 눌려 좌표가 어긋나므로 쓰지 않는다 (2026-12-26 확인). 전 방향 같은 캔버스 크기·원점. 알파가 캔버스 경계에 닿으면 잘린 것으로 보고 다시 만든다.
- 헤어 색 (2026-12-26 Roo 가이드·헤어 텍스처 스킬 참조해 개정): 게임이 HairColor 틴트(CutoutHair)를 입히므로 회색조만 쓴다. 3단계 스와치(밝음·중간·어두움)로 중간톤 면을 채우고, 명암은 부드러운 그라데이션으로 넣는다. 빛은 위에서 오므로 하이라이트는 위쪽, 그림자는 아래쪽에 모은다. 딱딱한 경계 명암과 강한 고유 색(파랑·빨강 등) 사전 채색 금지. 검정에 가까운 음영은 틴트 후에도 어둡게 남으므로 면적·농도를 조절한다. (기존 흰색 메인+5% 회색 단색 규칙은 이 규칙으로 대체한다.)
- 헤어 외곽선: 바깥 실루엣은 머리 외곽선 두께에 맞춘 굵은 검정선으로 명확하게, 안쪽 선(머리결·갈래 경계)은 검정이 아니라 어두운 스와치 색으로 옅고 얇게 그린다. 내부선을 전부 검정으로 그려 철망처럼 만들지 않는다. 큰 덩어리와 앞머리 방향이 작은 가닥보다 먼저 읽혀야 한다.
- 투명도: PNG RGBA, 배경 알파 0. 템플릿 두상·가이드선·잔여물이 남지 않게 하고, 반투명 픽셀은 가장자리 안티앨리어싱 범위로만 쓴다. 어두운·밝은 배경 양쪽에서 가장자리 번짐을 확인한다.
- 파일명·Def: 공백·특수문자 금지(_와 -만 허용), 방향 접미사 소문자, PNG. texPath에는 확장자·방향 접미사를 넣지 않는다. iconPath를 지정하지 않으면 south가 아이콘이 되므로 south는 아이콘으로도 정상이어야 한다. overrideShaderTypeDef는 명확한 이유가 있을 때만 쓴다.
- 검증: 프리뷰 합성으로 위치·눈 가림·잘림을 확인하고, 가능하면 게임에서 방향 전환·여러 머리색(어두운색·중간 갈색·금발·채도 높은 색)·다른 머리 형태를 확인한다. 게임 검증을 못 했으면 보고에 '게임 내 검증 미실시'라고 명시한다.
### 의상 렌더링·좌표 (2026-12-26 의상 텍스처 스킬 참조)

- RimWorld 1.7 실제 Def·렌더링 코드를 우선한다. 이전 버전 튜토리얼을 1.7 규칙으로 단정하지 않는다.
- 몸통 의상과 머리 장비는 별도 메시다: parentTagDef가 ApparelHead면 머리 메시, 그 외는 몸통 메시를 쓴다. 메시 선택과 파일 경로(체형 접미사) 판단은 별개다.
- 체형 접미사(`_<bodyType>`)는 LastLayer가 Overhead·EyeCover이거나 RenderAsPack()이 참이면 붙지 않는다. "모자라서 무조건 접미사 없음"으로 일반화하지 말고 실제 layers를 확인한다. 우리 옷은 Thin 기준 `_Thin` 접미사를 유지한다.
- 방향 파일은 south/north/east 기본, west는 Graphic_Multi 반전 재사용. 비대칭 장식이 뒤집히면 안 될 때만 west를 별도 제작한다.
- 캔버스·투명 여백·원점을 보존한다. 자동 트리밍·bbox 중심 재정렬·방향별 임의 리사이즈 금지.
- 머리 오프셋(headOffset)은 엔진이 런타임에 더한다. 실제 머리 장비·헤어 PNG에 미리 더하지 않는다(이중 이동). 합성 프리뷰에서만 머리 레이어를 이동한다.
- 좌표 환산(합성 참조용): pixelsPerGameUnit = 캔버스폭/1.5, pixelX = headOffset.x × 그 값, pixelY = -headOffset.y × 그 값. Thin headOffset (0.09, 0.34) 기준 128 캔버스에서 위로 29px, east 오른쪽 8px (Core BodyTypes.xml 확인).
- 측면 좌표: 몸통 중심은 East/West 모두 원점 (0,0), 머리 중심은 East (+0.09,+0.34)·West (-0.09,+0.34) (Thin 기준). bodyDrawOffset은 렌더 루트 전체 이동이라 머리-몸통 상대 위치로 계산하지 않는다. 합성 참조 시트에서 몸통 중심을 캔버스 중앙에 두면 128 캔버스 머리 중심은 정·후면 (64,35), east (72,35), west (56,35)다. 커스텀 렌더 트리·narrow 머리형 추가 보정이 있으면 최종 위치가 달라질 수 있다.
- 메시 크기는 몸통·머리 모두 기본 1.5×1.5, 헤어는 hairMeshSize(기본 1.5). 해상도를 키워도 표시 크기는 안 커진다.
- 색상: 의상은 DrawColor 틴트를 받는다. 염색 대상은 최종 색을 텍스처에 고정하지 말고 틴트 후에도 명암·디자인이 읽히게 한다. useWornGraphicMask를 켜면 CutoutComplex와 마스크 파일(`<방향>m.png`) 경로·채널 규약을 확인한 뒤 제작한다.
- wornGraphicData의 방향·체형 오프셋은 RenderAsPack인 경우에만 적용된다. 일반 의상 정렬을 이걸로 고치려 하지 말고 텍스처 캔버스·메시 기준으로 해결한다.
- 검수: 방향 전환, 색상 틴트, 겹쳐 입기, 머리 장비는 헤어·얼굴과 함께 확인한다. 게임 검증을 못 했으면 '게임 내 검증 미실시'로 명시한다.

### 프리뷰

- 개별 프리뷰: `docs/previews/` 아래 서브폴더로 분리한다 — 헤어 `docs/previews/hair/<Item>.png`, 모자 `docs/previews/headwear/<Item>.png`, 의상 `docs/previews/clothing/<Item>.png`. 576×576(3열 정·후·측면 × 2행), 파일당 1MB 미만. 하나씩 이미지와 파일명만 붙여 보여준다 (2026-12-26 사용자 지시).
- 개별 점검 프리뷰 합성: 위 행은 몸통 뒤+옷+머리 앞(헤어·모자는 아이템 앞), 아래 행은 아이템 뒤+체형 앞 반투명 25%. 머리 배치는 Thin headOffset (0.09, 0.34) 공식 기준 몸통 위 29px·east 오른쪽 8px(128 기준), 배율 1.0 (2026-12-26 확정).
- 워크샵 프리뷰: 가로 9칸 × 세로 3세트(한 시트 27벌), 576×576, 칸 64×192(세트마다 정면·후면·측면), 파일당 1MB 미만. `About/` 폴더에 직접 `workshop-preview-<번호>.png`로 넣는다(하위 폴더 금지, docs/previews에 두지 않는다). 헤어 전용 시트도 같은 배치로 만들어 번호를 이어 붙인다.
- `About/Preview.png` 아이콘 격자는 간격을 좁게 배치하고 헤어도 포함한다.
- Steam 창작마당 등록은 파일 교체와 별개 단계다. 같은 파일명으로 올리면 교체되고, 시트 수가 줄면 남은 옛 프리뷰를 지워 최종 장수와 순서를 확인한다.

### 검사 (통일)

- 수치 검사는 `tools/review_tool.py`의 `audit_item` 한곳만 따른다 (2026-12-27 사용자 지시). 전체 검사는 `--audit-all`(본 폴더+bak, 프리뷰 재생성, `tools/audit_report.txt`), 단일 항목은 `--audit-item <이름>`이며 같은 함수를 쓴다. 제작 시 설치 전에 항목마다 단일 검사를 돌리고, 문제가 나오면 고치고 재검사한다. 자체 스크립트로 bbox·덮임을 따로 재서 대체하지 않는다. 프리뷰 눈 확인은 병행한다.
- 기준: 옷 본체는 방향·아이콘 256, 윗단 y96~104(목장식 y88~95 허용), 밑단 y200~248, south/north 폭 100~112(113~128 케이프·넓은 치마 허용, 128 초과 실패), 중심 x128±8, 방향별 밑단 차이 16 이내, east 중심 x119±10, east 몸통 덮임 92% 이상, south=north 동일 금지. 옷 장식품(Layer_Belt·EyeCover)은 본체 좌표 기준을 적용하지 않고 256·아이콘·방향·동일 파일만 본다. 헤어는 256 정사각(west 있으면 같이), 경계 닿음 금지, 돔 윗단 y40~80, 중심 x128±10, 회색조. 헤드웨어는 south 밑단 y160 초과 시 얼굴 가림/커튼 의심, north 밑단이 south보다 낮지 않으면 정면 높게·후면 낮게 위반.
- 케이프·미니·긴 트레인 등 디자인상 east 덮임·east 중심 기준을 못 맞추면 프리뷰로 몸통 정렬을 확인한 근거를 보고에 명시한다. 조용히 통과 처리하지 않는다.
- 자연스러운 비율을 유지한다. 정량 판정과 자동 실패 조건은 15절 `audit_item` 표를 따른다.

## 15. 검사 도구 및 audit_item 기준

수치 검사는 `tools/review_tool.py`의 `audit_item`만 사용한다. 별도 측면 정렬 스크립트나 독립적인 임계값 설정은 사용하지 않는다.

- 단일 항목: `py -3 tools/review_tool.py --audit-item <이름>`. 해당 항목의 방향별 텍스처·아이콘·기하 기준을 검사한다. 문제가 있으면 수정 후 같은 명령으로 재검사한다.
- 전체 항목: `py -3 tools/review_tool.py --audit-all`. 저장소 텍스처와 형제 폴더의 `<모드폴더명> bak`(존재할 때)를 검사하고 프리뷰를 재생성하며 `tools/audit_report.txt`를 기록한다.
- 두 명령은 같은 `audit_item` 함수를 사용한다. 검사 통과는 미적 승인이나 사용자의 통과 확인을 대신하지 않는다.

### 공통 방향·캔버스 검사

- 기본 방향 파일이 없거나 방향 PNG가 정확히 256×256px가 아니면 실패한다. west PNG가 있으면 west도 검사한다.
- 헤어를 제외한 방향 텍스처의 알파 경계 상자가 캔버스 가장자리에 닿으면 잘라내기 오류 의심으로 실패한다. 헤어도 별도 검사에서 경계 접촉을 실패 처리한다.
- 분리된 작은 알파 조각이 있을 때, 가장 큰 조각 면적의 5% 미만이면서 20px 이상이고 캔버스 가장자리 8px 이내에 있으면 잔재 문제로 판정한다.
- south와 north 파일의 MD5 해시가 같으면 실패한다.

### 일반 의상 본체 검사

| 검사 항목 | 권장값·메모 | 자동 실패 조건 |
|---|---|---|
| 윗단(top) | y96~104 권장. y88~95는 목 장식이면 메모로 허용. y105~112는 자동 실패가 아니지만 권장 구간 밖 | y88 미만 또는 y112 초과 |
| 밑단(hem) | y200~248 권장(미니 200~216, 보통 224~232, 롱 240~248). y192~199 및 y249~252는 자동 실패가 아니지만 권장 구간 밖 | y192 미만 또는 y252 초과 |
| south/north 폭 | 100~112px 정상. 113~128px은 메모(케이프·넓은 치마 디자인일 때만 사용) | 100px 미만 또는 128px 초과 |
| south/north 중심 | x128 기준 ±8px 이내 | x128±8px 범위 초과 |
| 방향별 밑단 차이 | south/north/east 간 차이 16px 이내 | 최대·최소 밑단 차이 16px 초과 |
| east 중심 | x119 기준 ±10px 이내 | x119±10px 범위 초과 |
| east 몸통 덮임 | `docs/body-reference/Naked_Thin_east.png`의 지정 몸체 알파 샘플 중 92% 이상 덮기 | 덮임률 92% 미만. 기준 PNG가 없으면 검사 생략과 함께 문제로 보고 |

- `LillyClothes_Layer_Belt`, `EyeCover`, `LillyClothes_Layer_Top`, `LillyClothes_Layer_Bottom`은 의상 본체의 top/hem/width/center/east coverage 및 방향별 밑단 차이 검사를 적용하지 않는다. 공통 방향·캔버스·가장자리·south=north 검사 및 의상 아이콘 검사는 유지한다.

### 헤드웨어 검사

- 방향 파일 누락, 256×256px가 아닌 PNG, 잘린 경계 및 south/north 동일 파일은 실패한다.
- south 밑단 y160 초과는 얼굴 가림 또는 커튼형 실루엣 의심으로 실패한다.
- north 밑단 y값이 south보다 크지 않으면(북쪽 밑단이 캔버스에서 더 아래로 내려오지 않으면) 앞면과 뒷면의 높이 관계 위반으로 실패한다.

### 헤어 검사

- 방향 PNG는 256×256px 정사각형이어야 한다. 경계 접촉은 실패한다.
- 알파 경계 상자 윗단은 y40~80이어야 한다.
- south/north 중심은 x128 기준 ±10px 이내여야 한다.
- south/north/west 폭은 170px 초과 시 메모, 235px 초과 시 실패다. east 폭은 160px 초과 시 메모, 175px 초과 시 실패다.
- east 중심은 x95~140 범위여야 한다.
- 32×32 축소 이미지에서 알파가 128을 초과하는 픽셀의 RGB 채널 간 최대·최소 차이 평균이 18을 초과하면 회색조가 아닌 것으로 판정해 실패한다.

자동 검사와 별도로 합성 프리뷰를 눈으로 확인한다. 실행하지 않은 검사는 완료로 표시하지 않는다.
## 16. 전체 레시피 일괄 등록과 Bill 반복 정책 (2026-12-25)

- 전체 등록은 Lilly-Clothes 소유 의류·헤드웨어의 자동 RecipeDef를 전용 재봉 작업대에 활성화하고, 이후 로드된 모든 지도(`Current.Game.Maps`)에서 건설되어 배치된 플레이어 소유 `LillyClothes_TailoringBench`마다 없는 Bill을 생성한다.
- Bill 존재 여부는 각 작업대의 `BillStack.Bills`에서 같은 RecipeDef를 기준으로 검사한다. 동일 RecipeDef Bill이 이미 있으면 중복 생성하지 않고, 기존 Bill의 반복 모드·수량·재료 필터·보관 설정은 변경하지 않는다.
- 신규 Bill에는 모드 옵션 `BulkRecipeBillMode`, `BulkRecipeBillCount`, `BulkRecipeBillIncludeEquipped`를 기본값으로 적용한다. `BulkRecipeBillIncludeEquipped`는 바닐라 `Bill_Production.includeEquipped`에 연결하며, 신규 Bill 생성 또는 기존 Bill 제거 후 재등록할 때만 설정한다. 옵션 변경이나 세이브 로드 시 기존 Bill을 순회·수정하는 코드를 추가하지 않는다. 기존 Bill의 `includeEquipped`, 반복 모드·목표/반복 수량·재료 필터·품질·저장 설정은 각각 개별 상태로 보존한다. 켜면 폰이 착용·장비하거나 직접 소지한 제품도 `RecipeWorkerCounter`의 목표 수량 계산에 포함한다. TargetCount는 해당 지도 완성품 수 기준이며, RepeatCount는 제작 반복 횟수, Forever는 무한 반복이다. `RecipeWorkerCounter.CanCountProducts`가 false인 레시피는 신규 Bill에 한해 같은 설정 수량의 RepeatCount로 대체한다.
- vanilla `BillStack.MaxCount`(15)는 기본 Add Bill 버튼 노출 조건으로만 사용된다. 자동 등록으로 Bill 수가 이를 넘을 수 있으므로 `BillStack_AddBillLimitPatch`는 Lilly-Clothes 전용 작업대의 Add Bill 버튼만 계속 표시한다. 다른 모드 작업대의 vanilla 동작은 변경하지 않는다.
- 표준 `BillUtility.MakeNewBill`를 통해 사용자가 새로 추가하는 Lilly-Clothes Bill에도 `BulkRecipeBillPolicyPatch`가 정책을 적용한다. 복사·붙여넣기 Bill과 이미 존재하는 Bill은 변경하지 않는다.
- 전체 등록 버튼은 기존 Bill을 유지하고 누락 Bill만 추가한다. 별도로 `Building.GetGizmos` postfix가 각 플레이어 소유 Lilly-Clothes 재봉 작업대에 **이 작업대 의상 레시피 재등록** 명령을 제공한다. 이 명령은 해당 작업대의 Lilly-Clothes 소유 RecipeDef에 연결된 모든 기존 Bill을 `BillStack.Delete`로 제거하고, 현재 `recipeUsers`에서 활성인 레시피만 한 번씩 재생성한다. 비활성(체크 해제) 레시피의 오래된 Bill도 삭제 대상에 포함한다. 다른 모드 RecipeDef 및 다른 작업대는 건드리지 않는다.
- 작업대 재등록은 기존 Lilly-Clothes Bill의 세부 설정을 의도적으로 초기화하므로 `Dialog_MessageBox.CreateConfirmation`으로 사전 확인을 받는다. 새 Bill에는 현재 반복 정책 및 `includeEquipped` 기본값을 적용한다. 재등록하지 않는 한 기존 Bill의 `includeEquipped` 값은 유지한다.
- 결과 보고에는 RecipeDef 활성화 수, 발견한 작업대 수, 신규 Bill 수, 기존 Bill 수, TargetCount 대체 수, 미지원 Bill 수를 구분한다. 작업대를 새로 건설한 뒤에는 전체 등록 버튼을 다시 눌러 누락된 Bill을 추가한다.

- 기본 몸체 숨김 Harmony 패치는 `PawnRenderNodeWorker_Body.CanDrawNow`에 적용된다. RimWorld 1.7의 `PawnRenderNodeWorker_Apparel_Body`는 이를 상속하고 base 메서드를 호출하므로 Postfix에서 `PawnRenderNode_Apparel` 노드는 반드시 제외한다. 그렇지 않으면 몸체 숨김 설정이 착용 의상 렌더링까지 차단한다.
## 17. 헤어 좌표 오류 기록 (FlowerTwinCurlHair, 2026-12-25)

- 헤어 전체 bbox 중심을 캔버스 중심에 맞추면 안 된다. 꽃 장식·트윈 컬처럼 좌우 비대칭인 헤어는 bbox 중심과 머리 돔 중심이 달라 돔이 얼굴에서 틀어진다. 정렬 기준은 머리 돔/얼굴 중심이다.
- south/north/east는 방향마다 좌표가 다르다. 같은 배율·같은 중심으로 일괄 처리하지 말고 방향별로 확인한다. east는 뒤통수(좌측) 외곽선 기준이다.
- 개별 의상 프리뷰는 `docs/previews/clothing/<Item>.png`의 576×576px를 표준으로 한다. 과거 `docs/previews/<Item>.png` 576×288 형식은 폐기하며, 옛 이미지를 잘라 새 프리뷰 규격으로 간주하지 않는다.


## Per-apparel dye configuration

- Dye permission is stored in `LillyClothesSettings.ColorableApparelDefNames` by apparel `defName`.
- Coloring is disabled by default. The Framework host captures original `CompColorable` properties and restores or removes them according to the per-Def allow-list after normal apparel settings are applied.
- The legacy `RemoveCompColorable` value is read only for one-time migration: old saves with the global option disabled migrate all currently loaded Lilly-Clothes apparel into the allow-list; old default-disabled saves remain disabled.
- `ApparelColorSettingsWindow` is the dedicated UI for per-Def toggles, search, and bulk allow/disable. Changes affect newly created Thing instances; do not claim that existing ThingComp instances are retroactively changed.
- Keep the Framework host's enabled features at `EquipmentSettingsFeatures.Apparel | EquipmentSettingsFeatures.ApparelAppearance` so existing preset-specific base-body hiding and ingredient-color settings remain available.
- Before applying Framework profiles, force each profile's legacy `RemoveCompColorable` field to false. The host then applies the per-Def allow-list after Framework settings. Do not remove `ApparelAppearance` from the enabled feature set merely to avoid its old color-removal field; that would also remove unrelated appearance controls.

## 악세사리 레이어 규칙 (2026-12-26 사용자 지시)
- 모자·머리 악세사리: `Overhead` 레이어 유지.
- 안경·마스크 악세사리: `EyeCover` 레이어 사용.
- 옷에 다는 장식품: `LillyClothes_Layer_Belt` 레이어를 사용하고, `bodyPartGroups`는 실제 부위(벨트=Waist, 가슴 브로치=Torso, 목 장식=Neck 등)에 맞춰 `Inherit="False"`로 전체 재정의한다. 일반 의상은 공통 그룹 목록을 그대로 상속한다.


## Random Apparel ownership boundary

- Random apparel ThingDefs (including the abstract apparel base), stats, apparel layer, storage category, dedicated tailoring workbench, implied recipes, source pool, item component, and worn-graphic patch are owned exclusively by Lilly Random Apparel (PackageId: Lilly.RandomApparel).
- Lilly-Clothes owns no random apparel Def, workbench, source-pool UI, or random texture editing/apply action. Its Framework preset targets must include only apparel whose ModContentPack is this mod's own Content.
- The legacy fields RandomTextureSourceDefNames and RandomTextureSourceDefsInitialized remain serialized only so Lilly Random Apparel can migrate settings from older Lilly-Clothes ModSettings. Do not initialize, edit, or expose the pool in this repository.
- The random apparel ThingDef keeps the legacy DefName LillyClothes_RandomTextureApparel so saved item references remain valid when the add-on is installed.
- The add-on keeps the item Scribe keys lillyRandomTextureSourceDefName and lillyRandomTexturePath. Do not change them without a migration.
- Do not use reflection to discover RandomApparelSettingsTabProvider and do not register any Random-Apparel custom tab in the Lilly-Clothes Framework settings host.
- All random texture pool browsing, selected/not-selected filtering, bulk add/remove, and Apply/Cancel actions belong to Lilly Random Apparel's own Equipment Settings window. Installing Lilly-Clothes must not add a second entry point or provide immediate-save integration UI.

## Remove all Lilly-Clothes recipe Bills

- The global remove operation adds every own apparel DefName to `DisabledRecipeApparelDefNames`, empties its recipe users, updates implied RecipeDefs, and refreshes worktable recipe caches.
- It deletes only Bills whose recipe products are Lilly-Clothes apparel from player-owned worktables on all loaded maps. Do not delete unrelated Bills.
- Register All removes exclusions and re-enables the dedicated Lilly-Clothes tailoring workbench recipes.
