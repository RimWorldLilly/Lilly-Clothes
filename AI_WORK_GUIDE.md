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
| 초기 구현 방향 | XML Def + 이미지 텍스처 및 필요한 C# Harmony 패치 |
| C# / Harmony | 기본 몸체 렌더링 숨김 Harmony 패치 구현, .NET SDK 10 프로젝트 사용 |
| PackageId | Lilly.Clothes |
| 상태 | 추상 ThingDef·HairDef·의류 Def·전용 작업대 및 렌더링 패치 구현 단계 |

### PackageId 및 독립성

- 이 저장소의 PackageId는 `Lilly.Clothes`다.
- Lilly-Clothes는 LillyDress 모드를 런타임·빌드 의존성으로 사용하지 않는다. 필수 런타임·빌드 의존성은 Lilly Framework와 Harmony 3.0이다. Lilly Apparel Layer Manager는 조건부 Def 메타데이터만 제공하는 선택적 연동이며 필수 의존성·컴파일 참조로 추가하지 않는다.
- 머리 부착 레이어 분류와 Framework 기본 렌더 노드 연결은 필수 의존성 `Lilly.Framework.Application.EquipmentApparelLayerUtility`가 담당한다. `Lilly.ApparelLayerManager`는 선택적 Def 메타데이터 추가에만 사용하며 C# 컴파일 참조나 필수 API로 사용하지 않는다.
- 커스텀 레이어 등록은 `LillyClothesCustomApparelLayerManager` 호환 어댑터가 저장된 Clothes 설정을 Framework `EquipmentCustomApparelLayer` 모델로 변환해 `EquipmentApparelLayerManager`에 위임한다. DefName 검증도 Framework API를 사용한다.
- 프리셋의 레이어 drawOrder는 Framework `EquipmentApparelLayerDrawOrderExtension`으로 적용한다. `LillyClothesApparelLayerDrawOrderExtension` 타입은 기존 Def 호환을 위해 유지하지만 새 적용 경로에서 생성하지 않는다.
- 기본 몸체 숨김은 Clothes 자체 옵션과 Framework `HideBaseBodyWhenWorn`의 별도 정책이다. 두 기능 모두 Apparel render node를 숨기지 않도록 유지한다.
- 기존에 다른 프로젝트에서 가져온 의상 에셋은 출처와 필요한 저작권·라이선스 고지를 유지한다. 새 의상 제작의 기준 텍스처로 그 저장소를 참조하지 않는다.

## 2. 확정된 사용자 요구사항

1. RimWorld 1.7용 현대 여성 의상 모드를 제작한다.
2. 현재 사용하는 RimWorld 1.7 설치본의 Core Pawn body/head 텍스처를 착용 형태와 정렬을 확인하는 기준으로 사용한다.
3. 기준 체형에 맞는 의상 텍스처를 제작한다. 실제 픽셀 크기와 위치는 원본 PNG를 확인한 뒤 결정한다.
4. 모드의 목적은 외형 꾸미기다. 성능·전투 밸런스 보너스를 부여하지 않는다.
5. 자체 ApparelLayerDef ID를 사용한다.
6. 최종 의상 PNG 해상도 기본값은 방향 256px, 아이콘 256px이다 (14절 참조).
7. 초기 일반 의상은 Female 체형만 제작한다. 모자·헤드기어 등 머리 장식품은 성별·체형 구분 없이 방향별 그래픽만 제작한다.

다음 사항은 아직 확정되지 않았다.

- 의상 종류, 개수, 세트 구성
- 체형별 별도 텍스처가 필요한지 여부와 지원할 체형 범위
- 방향별 텍스처 파일 구성과 실제 파일명 규칙
- 상의·하의·전신 의상의 구분과 자체 레이어 세분화
- 제작 재료, 제작 작업대, 가격 및 아이템 필수 속성
- 전용 작업대는 레시피 허용 목록(`ThingDef.recipeMaker.recipeUsers` 또는 명시적 `RecipeDef.recipeUsers`)과 폰의 자동 작업 연결(`WorkGiverDef.workType`·`fixedBillGiverDefs`)을 모두 조사·설정한다. Bills UI가 표시되는 것만으로 WorkType 작업 스케줄 연결이 완료된 것으로 간주하지 않는다.
- C# 코드 또는 외부 프레임워크의 필요 여부

이 항목을 AI가 임의로 확정하지 않는다. 근거가 충분한 기술적 세부사항은 조사 후 제안하고, 콘텐츠·밸런스 결정은 사용자 확정 사항으로 관리한다.

## 3. 참고 텍스처 및 아트 제작 규칙

기준 텍스처:
- 현재 설치된 RimWorld 1.7 Core의 Pawn body/head 텍스처
- 실제 PNG 파일명, 픽셀 크기, 투명 영역, 체형 변형 및 방향 규칙을 설치본에서 직접 확인한다.
- 다른 모드 저장소를 제작 기준으로 사용하지 않는다.

의상 이미지 생성 또는 편집 전에는 [rimworld-apparel-art 스킬](.agents/skills/rimworld-apparel-art/SKILL.md)을 읽는다. 실제 헤어스타일 이미지 제작 전에는 [rimworld-hairstyle-art 스킬](.agents/skills/rimworld-hairstyle-art/SKILL.md)을 읽는다.

특히 다음을 지킨다.

- 참고 폴더의 실제 파일 목록을 확인한다. 파일명, 이미지 크기, 알파 채널, 투명 영역, 방향, 체형별 변형을 조사한다.
- 확인하지 않은 해상도, 원점, 피벗, 기준선, 팔·다리 위치를 추측하지 않는다.
- 원본 머리·몸체 이미지는 수정하지 않는다. 별도 승인 전까지 새 모드의 의상 텍스처에 폰 몸체를 합쳐 넣지 않는다.
- 의상은 투명 배경의 착용 오버레이로 제작하고, 기준 폰 이미지와 합성하여 정렬을 확인한다.
- 해상도 기본값은 방향 256px, 아이콘 256px이다 (2026-12-26 사용자 지시, 기존 192px 상한 폐기). 여러 방향을 합친 아틀라스로 만들지 않고 방향별 파일로 둔다. 위치 표준은 14절 텍스처·비율을 따른다.
- 픽셀 아트의 선명한 경계와 원본의 픽셀 밀도를 유지한다. 부드러운 리사이즈, 안티앨리어싱, 흐림 효과를 임의로 적용하지 않는다.
- 여러 체형을 지원한다고 선언하기 전에 실제 기준 이미지 전부에 합성 검사를 수행한다.
- 정면·후면·측면 및 게임의 실제 회전 방향을 확인한다. 방향 파일의 수와 서픽스는 RimWorld 1.7의 실제 그래픽 로딩 규칙과 프로젝트 Def를 확인한 뒤 결정한다.
- 텍스처 기준 자료에 접근하지 못하면 이를 명시하고, 정확한 텍스처 제작이 완료된 것처럼 보고하지 않는다.

## 4. 프로젝트 파일과 구조

현재 실제 Def 기반 구조는 `Defs/Apparel/Apparel_Base.xml`, `Defs/Apparel/Apparel_Layers.xml`, `Defs/Hair/Hair_Base.xml`, `Defs/Buildings/Building_LillyClothes.xml`이며, `Patches/WorkGivers/DoBillsMakeApparel.xml`은 전용 작업대를 바닐라 재봉 WorkGiver에 연결한다. 실제 헤어스타일 제작 지침은 `.agents/skills/rimworld-hairstyle-art/SKILL.md`에 둔다. 구체 의상 Def와 텍스처는 `Defs/Apparel/` 및 `Textures/Apparel/` 아래에 있으며, 한국어·영어 번역은 `Languages/`에 있다. 기본 몸체 렌더링 숨김은 `Source/Patches/PawnRenderNodeWorkerBodyPatch.cs`의 Harmony 패치로 구현되어 있다. 공통 의상 설정은 필수 의존성 `Lilly.Framework`의 `EquipmentSettingsPresetHostBase`, `EquipmentPresetLibrary`, `EquipmentSettingsWindow`를 사용하며 이전 프리셋·대상 할당·공유 템플릿은 `LillyClothesFrameworkPresetMigration`에서 첫 실행 시 일회 이관한다. 로컬 빌드에는 Mods 폴더에서 이 저장소와 나란한 `Lilly-Framework/Assemblies/Lilly.Framework.dll`이 필요하고, GitHub Actions는 Framework 저장소를 `.build/Lilly-Framework`로 체크아웃한다. 게임 내 착용 및 Bills UI 테스트는 별도 실행이 필요하다.

2026-12-24 참고 이미지 기반 의상 8종(버건디 체크 리본 케이프 코트, 흑백 메이드 로리타, 핑크 꽃무늬 와이드 슬리브, 블랙 세일러, 버건디 마녀, 핑크 퍼 케이프 코트, 블루 로즈 메이드, 화이트 블루 리본)과 헤드웨어 2종(버건디 빅 리본, 버건디 마녀 모자)을 `Defs/Apparel/General/`·`Textures/Apparel/General/<Item>/`에 추가하고 의상별 미리보기와 창작마당 프리뷰 3장을 갱신했다. 제작법은 의상마다 2x2 시트(아이콘·남·북·동) 1장을 생성해 단색 배경을 제거하고 기준 몸체 좌표에 정렬하는 방식이었다.
같은 날 참고 이미지 12장을 기준으로 의상 12종(검정 레이스 케이프 로리타 드레스, 흑백 캣 메이드 드레스, 하늘색 눈꽃 퍼 케이프 드레스, 크림 퍼 리본 케이프 코트, 연보라 고양이 퍼 케이프 코트, 클래식 메이드 롱드레스, 블랙 핑크 밀리터리 드레스, 버건디 트위드 퍼 케이프 드레스, 버건디 화이트 로리타 드레스, 화이트 블라우스 체크 스커트 세트, 핑크 베어 퍼 코트, 네이비 크림 프린스 드레스)과 헤드웨어 3종(고양이귀 메이드 헤드드레스, 메이드 헤드드레스, 핑크 곰귀 후드)을 같은 방식으로 추가했다. 곰귀 후드는 머리 장식이라 코트와 분리한 별도 헤드웨어 아이템으로 구현했다.
이어서 참고 이미지 13장을 기준으로 의상 12종(하늘색 리본 케이프 코트, 검정 크림 고딕 로리타 드레스, 화이트 레이스 블라우스 스커트 세트, 베이지 퍼 케이프 코트, 핑크 여우 메이드 드레스, 네이비 스웨터 체크 스커트 세트, 진홍 티어드 드레스, 그레이 체크 아이돌 드레스, 그레이 퍼 케이프 코트, 버건디 토끼 목도리 코트, 크림 세일러 코트, 흑백 수녀 세일러 드레스)과 헤드웨어 3종(핑크 여우귀 헤드드레스·고양이귀 베레·그레이 체크 베레)을 같은 방식으로 추가했다. 중복 이미지 2장은 기존 아이템 대조·참조용으로만 사용했다.
이어서 참고 이미지 5장을 기준으로 의상 6종(크림 퍼 칼라 롱코트, 베이지 퍼 칼라 롱코트, 화이트 웨딩드레스, 백청 양 드레스, 핑크 케이프 원피스, 검정 용 자수 치파오)과 헤드웨어 2종(은색 티아라·양뿔 헤드드레스)을 같은 방식으로 추가했다. 퍼 칼라 롱코트는 한 이미지의 두 색상을 색상 변형 2종으로 제작했고, 버건디 트위드 퍼 케이프 드레스 중복 이미지 1장은 기존 아이템 대조용으로만 사용했다.
이어서 참고 이미지 10장을 기준으로 의상 10종(진파랑 오프숄더 코트 드레스, 핑크 딸기 로리타 드레스, 연보라 세일러 로리타 드레스, 블랙 골드 밀리터리 케이프 드레스, 흑백 코르셋 메이드 드레스, 하늘 줄무늬 세일러 원피스, 하늘색 눈꽃 퍼 코트 세트, 보라 코트 체크 스커트 세트, 블루 나비 드레스, 백핑크 중화풍 드레스)과 헤드웨어 3종(딸기 모자·화이트 마린 모자·화이트 눈꽃 베레)을 같은 방식으로 추가했다. 흑백 코르셋 메이드의 헤드드레스는 기존 메이드 헤드드레스와 겹쳐 분리하지 않았다.
2026-12-25 텍스처만 있고 Def가 없던 크리스마스 체크 드레스와 와인 세일러 드레스에 Def를 추가하고, south 복사본이던 north 텍스처를 뒷면으로 새로 제작했다. 이어서 의상 7종(진홍 벨벳 후드 케이프, 레드 후드 고딕, 백적 피아노 코트 세트, 보라 기모노 로리타, 흑백 롱 메이드, 백적 고양이 세일러 교복, 검정 나비 오프숄더)과 헤드웨어 1종(화이트 와이드 챙 모자), 가슴 길이 헤어 9종을 추가했다. 의상별 미리보기는 총 61장, 창작마당 프리뷰는 총 118종 8장 구성이다.
이어서 의상 25종(검정 하늘 리본 로리타 드레스, 남색 고양이귀 코트 드레스, 검정 회색 고딕 롱드레스, 남색 금테 연주자 드레스, 백 후드티 원피스, 핑크 자켓 체크 스커트 교복, 남보라 꽃 기모노, 크림 레이스 티어드 드레스, 백검 세일러 원피스, 백남 케이프 원피스, 적 가디건 체크 스커트 세트, 백보라 아이돌 제복, 검백 수녀 원피스, 백적 무녀 원피스, 핑크 세일러 원피스, 하늘 세일러 원피스, 하늘 세일러 교복, 적백 딸기 메이드 드레스, 핑크 벚꽃 기모노, 핑크 곰 메이드 로리타 드레스, 보라 메이드 롱드레스, 백적검 무녀 고딕 드레스, 핑크 리본 코트 드레스, 백 자켓 베이지 가디건 교복, 하늘 퍼 케이프 코트)과 헤드웨어 4종(하늘 빅 리본, 고양이귀 헤드밴드, 핑크 세일러 베레, 핑크 곰귀 헤드드레스), 가슴 길이 사이드 포니테일 컬 헤어 1종을 추가했다. 검정 나비 오프숄더 중복 이미지 1장은 생성하지 않았다. 창작마당 프리뷰는 총 146종 10장, About Preview 아이콘 격자는 160개다.
이어서 의상 29종(남색 케이프 교복, 백 니트 오프숄더 드레스, 검청 아이돌 제복, 핑크 자켓 세일러 교복, 백핑크 꽃 오프숄더 드레스, 핑크 체크 아이돌 드레스, 적백 차이나 메이드 드레스, 백청 교복, 남색 세일러 롱드레스, 백 세일러 롱드레스, 적 크리스마스 케이프 드레스, 하늘 퍼 후드 코트, 백검 오프숄더 메이드 드레스, 청백 별 드레스, 남색 로브 교복, 백 코트 갈색 리본, 백검 수녀 메이드 드레스, 검백 홀터 메이드 드레스, 검 로리타 백 레이스 드레스, 크림 더플 코트 적 체크 드레스, 검 빅 리본 드레스, 회색 체크 빅 리본 드레스, 백청 프릴 재킷, 검백 십자가 메이드 드레스, 하늘 체크 세일러 드레스, 핑크 체크 세일러 드레스, 적 퍼 코트, 검 케이프 코트 백 칼라, 남백 학원 제복)과 헤드웨어 6종(남색 베레, 꽃 머리띠, 오프숄더 메이드 헤드드레스, 수녀 베일, 하늘 체크 세일러 베레, 핑크 체크 세일러 베레), 가슴 길이 양갈래 번 컬 헤어 1종을 추가했다. 창작마당 프리뷰는 총 182종 13장, About Preview 아이콘 격자는 193개다.

## 5. ThingDef 및 HairDef 상속 구조

- `LillyClothes_EquipmentBase`는 `ApparelMakeableBase`를 부모로 하는 모든 의류형 장비의 공통 추상 Def다. Fabric 재료 수량 45, 최대 내구도 10000, 제작 작업량 1000, Mass 0.5, graphicClass Graphic_Multi를 공통 설정하며 전투·이동·환경 성능 보너스를 추가하지 않는다.
- 공통 색상/렌더링도 이 부모 Def에서 관리한다. `recipeMaker.useIngredientsForColor=false`를 지정해 Stuff 요구사항은 유지하면서 재료 색상이 제작 결과에 전달되지 않도록 한다. RimWorld 1.7의 `RecipeMakerProperties.useIngredientsForColor` 기본값은 true이며 `RecipeDefGenerator`가 자동 생성 `RecipeDef`로 값을 복사하므로, `UpdateImpliedRecipes`에서도 해당 값을 동기화한다.
- `CompColorable`은 Stuff 색상 전달을 막는 기능이 아니라 아이템의 수동 색상 변경을 제공하는 별도 컴포넌트다. 모드 옵션 `RemoveCompColorable`은 기본 true이며, 활성화되면 `LillyClothesApparelSettingsApplier`가 원본 `ThingDef.comps` 목록을 복원한 뒤 `CompColorable`만 제거한다. 비활성화하면 원래 컴포넌트 목록을 그대로 유지한다. 다른 컴포넌트를 보존해야 하므로 `comps Inherit="False"`로 전체 목록을 비우지 않는다. 옵션은 새 아이템에 즉시 적용되고, 기존 아이템은 세이브를 다시 불러올 때 현재 Def의 컴포넌트 구성으로 초기화된다.
- `ColorGenerator_Options`의 단일 선택지는 RGBA(1,1,1,1)로 고정하고 `graphicData`는 `Graphic_Multi`, `Cutout`, 흰색 `color`를 공통 설정한다. 이 설정은 완성형 PNG에 추가 그래픽 틴트가 적용되지 않게 한다. 구체 Def에서 중복 작성하거나 다른 색으로 재정의하지 않는다.
- **공통 항목은 하위 Def에 작성하지 않는다.** costStuffCount, stuffCategories, statBases(MaxHitPoints·WorkToMake·Mass), graphicClass·shaderType·graphicData color, colorGenerator, comps의 공통 색상 컴포넌트, recipeMaker, bodyPartGroups, layers, shellRenderedBehindHead, description(일반 의류는 ClothingBase, 악세사리는 AccessoryBase, 헤드웨어는 HeadwearBase의 공통 설명)은 베이스(EquipmentBase/AccessoryBase/NeckAccessoryBase/ClothingBase/HeadwearBase/HairBase)에서만 관리한다. 구체 Def에는 defName, label, texPath, apparel/wornGraphicPath만 쓴다. 아이템별로 정말 다른 값이 필요할 때만 예외로 재정의하고 그 이유를 남긴다.
- RimWorld 1.7은 `ThingDef.recipeMaker`에서 `Make_<defName>` 형식의 제작법을 자동 생성한다. 공통 Def의 `recipeMaker.recipeUsers Inherit="False"`는 `LillyClothes_TailoringBench`만 지정하므로 의상·헤드웨어·악세사리의 자동 제작법은 모두 전용 작업대에만 표시된다. 새 의류나 악세사리를 추가할 때 별도 RecipeDef를 중복 작성하지 말고 이 상속을 유지한다.
- `LillyClothes_AccessoryBase`는 `LillyClothes_EquipmentBase`를 상속하며 악세사리 ThingCategory와 공통 설명을 제공한다. `LillyClothes_HeadwearBase`와 `LillyClothes_NeckAccessoryBase`는 이 베이스를 상속한다.
- `LillyClothes_HeadwearBase`는 `LillyClothes_AccessoryBase`를 상속한다. 기본 적용 부위는 머리 전체인 `FullHead`, 레이어는 `LillyClothes_Layer_Overhead`다.
- `LillyClothes_NeckAccessoryBase`는 `LillyClothes_AccessoryBase`를 상속한다. 목 장식용 `Neck` 부위와 `LillyClothes_Layer_Belt` 레이어를 공통 지정하므로 초커·목걸이·넥타이 등은 이 베이스만 상속하고 개별 Def에 카테고리·레이어·부위 목록을 반복 입력하지 않는다.
- `LillyClothes_ClothingBase`는 `LillyClothes_EquipmentBase`를 상속한다. 머리부터 발까지 기본 인체 전체를 덮는 `bodyPartGroups`와 `LillyClothes_Layer_Outer`를 제공한다. RimWorld 1.7 Core의 유효한 인체 그룹(`FullHead`, `Neck`, `Torso`, `Shoulders`, `Arms`, `Hands`, `LeftHand`, `RightHand`, `Waist`, `Legs`, `Feet`)만 사용하며, 존재가 확인되지 않은 `MiddleFingers`는 사용하지 않는다. 개별 아이템에서 별도 부위 목록을 추가할 경우 XML 상속 규칙상 부모 목록에 항목이 추가될 수 있으므로 의도적인 전체 재정의가 필요하면 `Inherit="False"`를 명시한다.
- `LillyClothes_HairBase`는 `HairDef`를 부모로 하는 실제 헤어스타일 전용 추상 Def다. RimWorld 1.7의 `HairDef`는 `StyleItemDef` 계층이며 `ThingDef` 또는 `Apparel`이 아니다. 공통 기본값은 `<styleGender>Any</styleGender>`이고, 구체 헤어 Def에서 필요에 따라 `Female` 또는 `Male` 등으로 재정의한다. 구체 헤어 Def는 `label`, `texPath` 및 필요한 스타일 태그를 직접 지정한다. 헤어스타일은 폰의 스타일 정의이므로 인벤토리 장비·제작 레시피·재봉 작업대와 연결하지 않는다. 구체 헤어스타일은 `Defs/Hair/General/Hair_<Name>.xml`과 `Textures/Hair/General/<Name>/`에 있으며, 2026-12-25 기준 가슴 길이 11종(긴 생머리, 긴 웨이브, 트윈테일, 포니테일, 히메컷, 긴 곱슬, 옆가르마 긴 머리, 반묶음 긴 머리, 낮은 트윈테일, 사이드 포니테일 컬, 양갈래 번 컬)이 있다. 헤어는 가슴까지 내려오는 길이만 제작한다.
- 구체 의류는 `LillyClothes_ClothingBase` 또는 상의·하의 전용 베이스를 상속하고, 머리 장식은 `LillyClothes_HeadwearBase`, 목 장식은 `LillyClothes_NeckAccessoryBase`를 상속한다. 목 장식 Def에 `thingCategories`, `layers`, `bodyPartGroups`를 반복 작성하지 않는다. 추상 Def에 아이템별 이름, 아이콘, 착용 그래픽 경로, 재료 또는 제작 작업량을 임의로 넣지 않는다.
- RimWorld 1.7 바닐라 `ApparelGraphicRecordGetter.TryGetGraphicApparel`은 마지막 레이어가 `Overhead` 또는 `EyeCover`일 때 체형 접미사를 생략한다. Lilly-Clothes의 `ApparelGraphicRecordGetterBodyTypeSuffixPatch`는 `EquipmentApparelLayerUtility.IsHeadAttachedLayer`로 커스텀 머리 부착 마지막 레이어를 판별하고 원본 그래픽 경로를 사용한다. 사용자 지정 Manager 패턴도 이 경로에 반영된다.
- 일반 의류는 `LillyClothes_Layer_Outer`를 기본 사용한다. 상의·하의·전신 의류 간 동시 착용 조합은 개별 Def와 추가 레이어를 설계할 때 결정하고 게임에서 확인한다.

## 실제 헤어스타일 제작 규칙

- 실제 헤어스타일은 `HairDef` / `StyleItemDef` 계층만 사용한다. 착용형 머리 장식품은 기존 `LillyClothes_HeadwearBase`를 사용한다.
- 공통 부모는 `LillyClothes_HairBase`이며 파일은 `Defs/Hair/Hair_Base.xml`이다.
- 구체 Def·텍스처 파일명, texPath, 방향 접미사, 아이콘 규칙은 [rimworld-hairstyle-art 스킬](.agents/skills/rimworld-hairstyle-art/SKILL.md)을 단일 기준으로 삼는다.
- 헤어와 의류 모두 `Graphic_Multi`의 북·동·남·서 네 슬롯을 사용한다. `_north`, `_east`, `_south`를 기본 자산으로 두며, 서쪽이 비대칭이면 `_west`를 별도 제작하고 그렇지 않으면 동쪽 텍스처의 자동 반전을 사용할 수 있다.
- HairDef의 `texPath`는 그대로 사용되며 Apparel 체형 접미사가 붙지 않는다. 기본 스타일 아이콘은 `texPath + "_south"`이므로 별도 `iconPath`가 없으면 남쪽 파일이 필요하다.
- 기본 그래픽은 `CutoutHair` 셰이더와 Pawn 헤어 색상을 사용한다. `styleGender`는 성별 제한이 아닌 선택 가중치에 영향을 주고, `styleTags`는 연령 필터 및 스타일 선택에 영향을 줄 수 있으므로 검증된 태그만 사용한다.
- 헤어스타일에는 의상 해상도 규칙, `_Female` 접미사, Apparel 레이어, 제작 작업대, recipeMaker를 적용하지 않는다. 캔버스는 RimWorld Core 헤어 텍스처와 게임 렌더링을 비교해 정한다.
- 구체 헤어스타일 10종이 추가되어 있으며 전부 가슴 길이, 중립 명암 텍스처, styleGender Any(베이스 기본값), styleTags 없음이다. 한국어·영어 라벨은 `Languages/<언어>/DefInjected/HairDef/HairDef.xml`에 있다.

## 6. 의상 레이어 및 게임 밸런스 정책

### 5.1 외형 꾸미기 목적

이 모드는 외형 꾸미기가 목적이다. 의상을 입었다는 이유로 폰의 전투력·생산력·이동력·생존력이 올라가서는 안 된다.

- 내구도(MaxHitPoints 등 실제 1.7에서 확인한 내구도 필드)와 아이템 생성·취급에 필수적인 값만 설정한다.
- 이동 속도, 작업 속도, 운반량, 조작 능력, 방어력, 보온·단열, 독성 환경 저항, 진공 저항, 면역, 기분 등 성능을 높이는 스탯·컴프·능력치를 추가하지 않는다.
- 기본 게임의 값이 적용되는 속성은 불필요하게 덮어쓰지 않는다.
- 다른 의류 모드의 치트 성능 스탯을 복사하거나 상속하지 않는다.
- 아이템의 mass, market value, stuff 및 recipe 등 게임에서 아이템을 정의·획득하는 데 필요한 속성은 실제 1.7 기준을 확인해 필요한 만큼만 설정한다. 이 값도 임의의 성능 보너스로 사용하지 않는다.

### 5.2 자체 착용 레이어

- 의상은 이 모드 전용 ApparelLayerDef ID를 사용한다. Def 이름은 프로젝트 고유 접두사 LillyClothes_로 관리한다.
- 일반 의류와 Lilly-Clothes 소유 모자·머리 장식품은 프로젝트 전용 레이어를 사용한다. 머리 장식품은 `LillyClothes_Layer_Overhead`를 사용하고 전용 Harmony 패치로 체형 접미사를 생략한다. 바닐라 `Overhead`를 모드 소유 Def에 직접 지정하지 않는다.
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
- PackageId는 `Lilly.Clothes`로 확정되었다. About/About.xml과 모드 메타데이터는 이 식별자를 일관되게 사용하며, 다른 모드의 PackageId를 변경하거나 전제로 삼지 않는다.

## 10. 작업 시작 전 체크리스트

- [ ] 저장소 메인 README.md를 읽었다.
- [ ] RimWorldModBase 공통 README.MD를 읽었다.
- [ ] 현재 작업에 필요한 SKILL.md를 직접 읽었다.
- [ ] 실제 헤어스타일 작업이면 rimworld-hairstyle-art SKILL.md를 읽고 파일명·방향·아이콘 규칙을 적용했다.
- [ ] 수정 대상 파일과 관련 Def·텍스처·경로를 실제로 확인했다.
- [ ] 참조 체형의 PNG 크기와 정렬 정보를 확인했다.
- [ ] 미확인 사항을 확정 사실로 기록하지 않았다.
- [ ] 사용자 확정 디자인과 콘텐츠 범위를 유지했다.
- [ ] 일반 의상은 초기 범위인 Female 변형만 제작한다.
- [ ] 모자·헤드기어는 방향별 그래픽만 제작하고 체형·성별 변형을 중복 생성하지 않는다.
- [ ] 최종 의상 PNG가 방향 256px, 아이콘 256px 기본 규격이다.
- [ ] 자체 ApparelLayerDef ID를 사용하고 겹쳐 입기 및 그리기 순서를 확인했다.
- [ ] 내구도·필수 아이템 값 외에 성능 보너스를 추가하지 않았다.
- [ ] 검증하지 않은 결과를 완료 처리하지 않았다.


## 아이콘 및 파일명 규칙

모든 의상 아이템은 게임 인벤토리에서 표시될 아이콘을 반드시 가져야 한다. 폰에 입혀지는 그래픽만 있고 아이콘이 없는 상태는 완료로 보지 않는다.

- 기본 아이콘 파일은 `<ItemName>.png`이며, `graphicData.texPath`가 이 기본 파일을 참조한다.
- 착용 그래픽은 `apparel.wornGraphicPath`로 연결한다. 각 의류 Def의 `graphicData.texPath`와 `wornGraphicPath`는 동일한 텍스처 파일명 stem을 사용하도록 확인한다.
- 방향별 착용 파일은 `<ItemName>_east.png`, `<ItemName>_north.png`, `<ItemName>_south.png` 패턴을 사용한다.
- 일반 의상은 초기 단계에서 `Thin`만 지원한다. 필요한 체형별 파일은 `<ItemName>_Thin_<Direction>.png` 형식으로 만든다. `Male`, `Fat`, `Hulk`, `Female` 등 다른 변형은 사용자가 지원 범위를 확장하기 전까지 만들지 않는다.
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


## 측면 바디 기울기와 의상 정렬 규칙

측면 바디 원본 스프라이트의 자세와 기울기를 의상 텍스처에도 그대로 반영한다.

- 측면 바디 원본이 수직축에서 약간 기울어져 있다면 의상도 같은 방향과 정도로 기울여 그린다.
- 옷의 중심축을 임의로 수직에 맞추거나, 바디의 기울기를 상쇄하도록 반대 방향으로 기울이지 않는다.
- 목·어깨·가슴·허리·골반 등 바디 기준점과 의상 기준점을 같은 기울기 흐름에 맞춰 정렬한다.
- 옷자락, 솔기, 주름 및 장식도 착용자의 기울어진 자세에 자연스럽게 이어지도록 배치한다. 단순히 완성된 옷 이미지를 회전시키는 것만으로 처리하지 말고 실루엣과 세부 형태를 함께 조정한다.
- 정렬 검사는 측면 바디 원본 위에 의상 오버레이를 합성해 수행한다. 어깨·허리·골반 기준선이 바디와 어긋나거나 옷만 똑바로 서 보이면 수정한다.
- 원본의 실제 기울기 각도와 좌표는 PNG를 측정해 확인한다. 임의의 고정 각도를 추측해 적용하지 않는다.

## 체형 기준 부위 표시

림월드 캐릭터는 몸통과 머리만 그리는 2등신 비율이다. 의상은 원본 몸통(`Naked_Female_*`)과 머리(`Female_Average_Normal_*`)에 합성해 확인한다.

- 측면(east)에서 오른쪽으로 나온 삼각형 부분이 가슴이다. 그 아래 들어간 곳이 허리, 아래쪽 큰 덩어리가 배·골반이다.
- 정면·후면도 같은 높이 기준으로 가슴·허리·배 위치를 맞춘다.
- 가슴만 툭 튀어나오게 그리지 않는다. 옷 상체는 몸통 덩어리를 덮는 두께로 그리고, 등쪽에 몸 윤곽(검은 선)이 보이지 않게 한다.
- 측면은 몸 기울기에 맞춰 살짝 기울인다.
- 정면·후면·측면 디자인 요소(리본, 레이스, 밑단 등)는 서로 일치해야 한다.
- 한 벌씩 미리보기(몸통+머리 합성)를 확인한 뒤 커밋한다.

![체형 부위 표시](docs/body-reference.png)

### 의상 텍스처 제작 경험 (하라주쿠 로리타 드레스 기준)

- 미리보기는 원본 몸통(`docs/body-reference/Naked_Female_*`) 위에 옷을 얹고 머리(`Female_Average_Normal_*`, y -40 오프셋)를 배치해 정면·후면·측면을 나란히 보여준다. 한 벌씩 확인받고 커밋한다.
- 림월드 캐릭터는 팔·쇠골이 없는 2등신 몸통+머리 디자인이다. 옷에 팔 구멍, 쇠골선, 소매(팔 부분)를 그리지 않는다.
- 가슴을 강조하거나 가슴만 툭 튀어나오게 그리지 않는다. 정면 가슴 위치는 몸통 가슴 한가운데 높이에 맞추고, 상체는 몸통 덩어리를 덮는 한 덩어리로 그린다.
- 측면은 몸 기울기에 맞춰 약 15도 더 기울인다. 측면 등쪽을 덜 그리지 말고 등판과 등 리본까지 그린다(또는 후면을 드러내는 디자인으로 일관되게).
- 치마 폭을 너무 크게 부풀리지 않는다. 부풀림은 곡선보다 직선(A라인)에 가깝게 한다.
- 정면·후면·측면 디자인 요소는 일치해야 한다. 한 방향에만 있는 요소(예: 하단 검정선)를 만들지 않고, 치마 중간 리본 같은 요소는 모든 방향에 유지한다.
- 등쪽에 몸 윤곽 검은 선이 보이면 옷이 얇거나 위치가 어긋난 것이다. 단순히 늘리지 말고 다시 그린다.
- 가이드용 이미지와 원본 바디·머리는 참고용이므로 `Textures/`가 아닌 `docs/` 아래에 둔다. 게임이 텍스처로 읽으면 헷갈린다.
- 새 의상 이미지를 올릴 때는 Def도 같은 작업으로 함께 올린다. 텍스처만 먼저 올리고 Def를 빠뜨리지 않는다.
- 측면 텍스처는 미리보기에서 몸통과 겹쳐 위치를 픽셀 단위로 조정한다. 좌상단 등·목이 살짝 보이면 옷을 옮기거나 목·등 부분을 몇 픽셀 확장해 덮는다. 기울기는 기본 15도에서 시작해 디자인에 따라 5도 단위로 줄인다.
- 원본 디자인에 모자·후드가 있어도 머리 텍스처와 겹치면 제거하고 칼라로 대체한다.
- 측면 디자인이 현실 사람처럼 얇아지는 이유: 이미지 생성 모델이 기본적으로 현실 인체 측면 비율로 그리기 때문이다. 측면 프롬프트에는 항상 "short thick torso, front-to-back thick, chibi 2-head"를 명시하고, 미리보기에서 등쪽 몸 윤곽이 보이면 다시 그린다.
- 옷 하나를 만들 때마다 정면·후면·측면 미리보기를 `docs/previews/<ItemName>.png`로 등록한다. 미리보기는 576x288(세로 절반, 상하 여백 제거), 정·후·측면을 나란히 배치하고, 파일당 1MB 미만으로 한다. 한 장으로 모자라면 여러 장으로 나눈다.
- 창작마당 프리뷰 이미지에는 등록된 모든 옷을 다 보여준다. 프리뷰는 576x576 정사각형, 옷 한 벌당 64x192 세로 칸(정면·후면·측면을 세로로 배치), 파일당 1MB 미만, 한 장으로 모자라면 여러 장으로 나눈다. 옷을 추가할 때마다 프리뷰를 갱신해 같이 커밋한다.
- 치마는 부채꼴로 퍼지되 굴곡 없이 직선으로 퍼진다. 등허리부터 치마단까지 곡선·불룩함 없이 직선 실루엣을 유지한다.
- 원본 디자인에 모자가 있으면 모자는 별도 헤드웨어 아이템으로 구현한다.
- 부풀리거나 키울 때 복사-붙여넣기로 패턴을 중복시키지 않는다. 다시 그리거나 자연스럽게 변형한다.
- 픽셀 변형(왜곡)으로 치마가 잘리면 조작하지 말고 다시 그린다.
- 측면은 실제 사람 허리 기준으로 그리지 않는다. 허리 곡선 없는 짧고 두꺼운 통형 몸통 기준.
- 치마단 등 디자인은 정면 버전을 기준으로 모든 방향을 일치시킨다.
- 측면 텍스처는 기본으로 시계방향 10도 기울여 배치한다.
- 측면(east)을 그릴 때 치마 앞단을 강제로 들어 올리지 않는다. 앞단은 자연스럽게 떨어지게 그린다 (2026-12-25 사용자 지시). 해상도 기본은 방향 256px/아이콘 256px이며(14절), 길이가 부족한 경우 앞단을 억지로 올리는 대신 캔버스 세로를 키워 자연스러운 길이로 그린다.


## 12. 전신 의상 및 머리 전체 커버리지 결정 (2026-12-24)

- `LillyClothes_AccessoryBase`가 악세사리 ThingCategory와 공통 설명을 제공하며 `LillyClothes_HeadwearBase`는 이를 상속한다.
- `LillyClothes_HeadwearBase`는 `FullHead`와 `LillyClothes_Layer_Overhead`를 사용한다. 바닐라 Overhead 전역 drawOrder는 변경하지 않는다.
- 목 장식은 `LillyClothes_NeckAccessoryBase`를 상속해 `Neck`와 `LillyClothes_Layer_Belt`를 공유한다.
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
- ThingCategory: 원본 ThingCategory 유지, 선택한 `ThingCategoryDef` 목록으로 교체, 또는 Lilly-Clothes 전용 카테고리 사용을 지원한다. 전용 카테고리는 `Defs/ThingCategoryDefs/LillyClothes_PresetCategory.xml`에서 vanilla `Apparel` 아래 `LillyClothes_PresetCategory`를 상위 분류로 두고, 하위에 `LillyClothes_PresetCategory_Clothing`(의류)과 `LillyClothes_PresetCategory_Accessory`(악세사리)를 둔다. 계층은 `물건 > 의류 > Lilly-Clothes > 의류/악세사리`다. ClothingBase/TopBase/BottomBase는 의류, HeadwearBase는 악세사리이며, ClothingBase 상속이지만 Layer_Belt인 옷 장식품은 개별 Def에서 `thingCategories Inherit="False"`로 악세사리를 지정한다. 런타임(FrameworkSettingsHost.ApplyTargets, ApparelSettingsApplier)은 상위 카테고리를 직접 붙이지 않고 레이어(Overhead/LillyClothes_Layer_Overhead/EyeCover/Layer_Belt=악세사리, 그 외=의류) 기준 하위 카테고리만 유지하며, 다른 모드 카테고리는 건드리지 않는다. `UseLillyClothesPresetCategory`가 활성화되면 선택 목록 교체보다 우선한다.
- Trade Tags: `ThingDef.tradeTags`를 원본 유지 후 선택 값 추가하거나, 선택 값으로 교체한다.
- Crafting Materials: `costList`, `costListForDifficulty`, `costStuffCount`, `stuffCategories`, `stuffCategorySummary`를 스냅샷/복원한다. 커스텀 고정 재료 목록이 빈 경우 고정 재료를 제거한다. Stuff 사용/수량/StuffCategory는 독립 선택한다.
- Crafting Options: `recipeMaker.productCount` 및 `workAmount`를 설정한다. 원본 recipeMaker가 없는 ThingDef에 새 제작법을 임의 생성하지 않는다.
- Recipe Worktables: `recipeMaker.recipeUsers`를 KeepOriginal / Add / Replace / None으로 설정한다. 기존 `DisabledRecipeApparelDefNames` 개별 레시피 제외는 별도 기능으로 유지하며 RecipeDef.recipeUsers와 작업대 캐시를 계속 갱신한다.
- Apparel Tags: `apparel.tags`를 유지+추가 또는 교체한다.
- Body Parts: `apparel.bodyPartGroups`를 선택 BodyPartGroupDef로 교체한다. 명시적으로 빈 목록을 고른 경우 빈 목록도 적용한다.
- Apparel Layers: `apparel.layers`를 유효 DefName 목록으로 교체한다. 유효한 ApparelLayerDef가 하나도 없으면 빈 레이어로 바꾸지 말고 원본 레이어를 유지한다.
- Custom Apparel Layers: 사용자 입력 DefName·label·drawOrder는 기존 Clothes ModSettings 스키마에 저장한다. `LillyClothesCustomApparelLayerManager`는 호환 어댑터로 동작하고 실제 DefDatabase 등록, 충돌 거부 및 고유 shortHash 할당은 Framework `EquipmentApparelLayerManager`에 위임한다. 설정에서 삭제한 런타임 Def는 현 세션의 DefDatabase에서 안전하게 제거하지 않으므로 실제 제거는 게임 재시작 후 반영된다.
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

## 14. 2026-12-25 확정 작업 규칙 (이전 내용과 충돌 시 이 절 우선)

### 진행 방식

- 한 번에 사진 하나에 해당하는 한 세트씩만 만든다 (2026-12-26 사용자 지시). 여러 세트를 병렬로 만들지 않는다.
- 큐(지시 대기·다시 만들기 대기)가 끝나면 미처리 사진(dress)도 하나씩 진행한다 (2026-12-26 사용자 지시).
- 하나 완료될 때마다 채팅에는 처리한 이름만 남긴다 (2026-12-26 사용자 지시).

- `D:\dress`를 처리할 때는 먼저 알아서 이미지 해시 이름 바꾸기를 적용한다 (2026-12-26 사용자 지시). dress 바로 아래 이미지 파일명을 유사도 해시 pHash 64비트(16자리 hex)로 바꾸고 원래 확장자는 소문자로 유지하며, 같은 해시 중복은 1개만 남기고 나머지는 삭제한다(남길 우선순위: 이미 해시명인 파일, 그다음 큰 파일). 이미 해시명인 파일은 건너뛰고, `bak` 등 하위 폴더는 건드리지 않으며, 로그 파일은 만들지 않는다. 기준 스크립트는 `RimWorldModBase\rename_images_to_hash.py`다. 해시명으로 바꾼 뒤에 이미 만든 것·중복을 제외하고 제작을 진행하며, 사용한 이미지는 `dress\bak`으로 옮긴다.
- 옷/모자/헤어를 만들 때마다 걸린 시간을 기록한다 (2026-12-26 사용자 지시). 제작 시작 시 `py -3 tools\review_tool.py --creation-start <이름>`, 완료 시 `py -3 tools\review_tool.py --creation-finish <이름>`을 실행하면 `tools/creation_times.json`에 기록되고 판정/편집창 상단에 제작 시간이 표시된다. 초를 직접 알면 `--record-creation-time <이름> <초>`로 기록한다. 다시 만들 때도 같은 방식으로 새 제작 시간으로 갱신한다.
- 프리뷰는 이미지 하나에 파일명 하나만 붙여 보여준다. 합본·파일명 목록만으로 보여주지 않는다.
- 사용자가 통과시킨 것은 다시 보여주지 않는다. 통과 후에는 텍스트로만 확인한다.
- 수정한 프리뷰는 채팅 캐시 문제 때문에 반드시 새 파일명(`-v2`, `-v3`, …)으로 보여준다. 다시 그리면 샘플도 다시 만든다: 개별 프리뷰, 워크샵 프리뷰 칸, About Preview 아이콘.
- 프리뷰가 없으면 없다고만 보고하지 말고 다시 만들어 넣는다.
- 이미지 작업 중에는 문서를 갱신하지 않는다. 문서 정리는 사용자가 따로 요청할 때 한다.
- 커밋은 기본적으로 하지 않는다. 커밋 시점은 사용자가 정한다. 로컬 수정만 한 상태인지 구분해 보고한다.
- 정렬 검사 예외 목록(`tools/east_alignment_exceptions.txt`)에는 사용자가 명시적으로 통과시킨 것만 등록한다. 수정했다고 자동 등록하지 않는다. 통과 등록은 사용자 통과만으로 한다.
- 수정 전후 비교용 `-before` 파일은 만들지 않는다. 백업이 필요하면 저장소 밖 작업 폴더에 둔다.
- 사용자가 직접 수정한 텍스처는 건드리지 않고 샘플만 갱신한 뒤 통과 등록한다.
- "다시해"는 손질이 아니라 원본 이미지를 재참조해 완전히 새로 만드는 것이다.

### Def·라벨

- Def `<label>`은 영어로 쓴다. 한국어는 `Languages/Korean/DefInjected/...`, 영어는 `Languages/English/DefInjected/...`에 넣는다. 다국어 번역이 없는 경우에도 라벨은 영어다.
- 공통 항목은 하위 Def에 작성하지 않는다(5절 참조). 구체 Def에는 defName, label, texPath, wornGraphicPath만 쓴다(헤어는 defName/label/texPath).
- 캐릭터·브랜드명을 아이템 이름에 쓰지 않는다.

### 텍스처·비율

- 체형은 Thin 기준이다. 의상 파일은 `<Item>_Thin_south/north/east.png`, 헤드웨어는 체형 접미사 없이 방향 파일만, 헤어는 방향 파일만 쓴다. 기존 체형 참조 파일은 지우지 않는다.
- 해상도 기본값은 방향 256px, 아이콘 256px이다 (2026-12-26 사용자 지시, 기존 방향 128px·아이콘 192px와 192px 상한 규칙 폐기). 아이콘은 더 키우지 않는다. 단순 확대(늘리기) 금지: 고해상도로 새로 그려 256 캔버스로 축소하고, 외곽선은 256 기준 약 6px, 안티앨리어싱으로 부드럽게 한다. 이미 통과한 128px 옷은 그대로 두고 다시 만드는 것부터 256px로 교체한다 (게임 표시 크기는 픽셀 수와 무관하게 같아 섞여도 된다). 길이·장식 때문에 옷이 축소되면 캔버스 세로를 늘리되 배치 좌표는 유지한다.
- 옷 위치 표준 (2026-12-26 사용자 지시, 256 캔버스 기준): 윗단 기본 y96~104, 칼라·프릴·후드 등 목 장식만 y88까지 허용하고 목선 위로 올리지 않는다. 밑단은 미니 y200~216, 보통 y224~232, 롱 y240~248. south 내용 폭 100~112, 케이프·넓은 치마도 최대 128 (2026-12-26 폭 축소 지시로 갱신). 중심 x128. 전·후·측면 윗단·밑단 높이를 맞춘다. (기존 옷은 윗단이 머리쪽으로 올라간 것이 많아 이 표준으로 다시 맞춘다.)
- 림월드 폰은 머리·가슴·배의 3등신 치비 비율이다. 팔·쇠골·팔구멍을 몸 부위처럼 그리지 않는다.
- 가로로 늘려 비율을 깨지 않는다. 덮임률 숫자를 맞추려고 측면·정후면을 강제로 늘리지 않는다. 자연 비율이 먼저고 덮임률은 참고값이다.
- 가슴만 따로 튀어나오게 그리지 않는다. 상체는 몸통 덩어리를 덮는 한 덩어리로 그린다.
- 측면(east)은 짧고 두꺼운 몸통, 현실적인 허리 곡선 없음, 시계방향 약 10도 기울기(5도 단위 조정), 치마는 직선 A라인으로 퍼진다.
- 측면 치마 앞단을 강제로 들어 올리지 않는다. 치마 길이·밑단·모서리는 정면과 맞추고, 모서리가 각지게 꺾이지 않게 한다.
- 소매 길이와 형태는 정면·후면·측면이 서로 맞아야 한다. 아이콘·원본에 긴 소매·넓은 소매가 있으면 전 방향에 그리고, 측면 팔만 정후면보다 길게 그리지 않는다. 팔·소매의 유무와 형태는 전 방향에서 일관되게 유지한다.
- 사용자가 팔·소매 제거를 지시하면 지시한 방향(정후면·측면)에서 제거한다. 기본 규칙보다 사용자 지시가 우선한다.
- 측면 제작 팁: 똑바로 선 몸통 기준 파일 `docs/body-reference/Naked_Thin_east_rf.png` 위에 옷을 그린 뒤, 게임 내 몸통 기울기만큼 기울여 위치를 조정한다. 기울일 때 좌우가 뒤집히지 않았는지(앞뒤 방향이 바뀌지 않았는지) 반드시 확인한다.
- 정면·후면 폭은 좁게 유지한다. 가로로 넓게 부풀려 비율을 깨지 않는다.
- 목·머리가 옷에 묻히지 않게 한다. 칼라·후드·어깨 장식이 목과 머리를 삼키지 않도록 목둘레와 머리 아래 경계를 남긴다.
- 정면·후면·측면의 디자인 요소(리본, 레이스, 밑단, 장식 위치)는 서로 일치해야 한다. 한 방향에만 있는 요소를 만들지 않는다.
- 가슴만 따로 튀어나오게 그리지 않는다(위 비율 규칙과 동일). 상체는 몸통 덩어리를 덮는 한 덩어리로 그린다.
- 모자·후드가 머리 텍스처와 겹치면 별도 헤드웨어 아이템으로 분리한다.
- 모자·머리 장식 등 악세류는 모두 헤어 샘플을 참조해서 만든다 (2026-12-26 사용자 지시). 제작·수정·검증 시 방향에 맞는 `docs/body-reference/Matriarch_south.png`, `Matriarch_north.png`, `Matriarch_east.png`, `Matriarch_west.png`를 기준 헤어로 합성해 위치·크기·눈 가림·헤어 들어갈 공간을 확인한다. 헤어 샘플은 참조용이며 악세류 텍스처에 합쳐 넣지 않는다.
- 악세류 측면(east)은 의상처럼 몸통 기울기에 맞춰 무조건 Z축 회전(기울이기)할 필요가 없다 (2026-12-26 사용자 지시). 회전 여부와 각도는 고정 규칙으로 강제하지 않고, 헤어 샘플 위에서 가장 예뻐 보이는 모양·위치를 우선한다.
- 헤어는 머리카락이 가슴까지 내려오는 것만 만든다. 단 머리카락만 찍힌 사진은 짧아도 만든다. 헤어 텍스처에는 머리카락만 넣고 얼굴 윤곽·턱선·귀·몸 조각을 넣지 않는다. 정후면 헤어 폭 조정은 균일한 가로 축소만 쓴다(호리병 모양 금지).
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
- 바닐라 체형 접미사(`_<bodyType>`) 생략 조건은 LastLayer가 실제 `Overhead`·`EyeCover`이거나 `RenderAsPack()`이 참인 경우다. Lilly-Clothes의 `ApparelGraphicRecordGetterBodyTypeSuffixPatch`는 Framework의 `EquipmentApparelLayerUtility.IsHeadAttachedLayer` 판정에 따라 커스텀 머리 부착 마지막 레이어의 원본 `wornGraphicPath`를 사용한다. Manager 사용자 지정 패턴도 적용된다. 일반 의류는 Thin 기준 `_Thin` 접미사를 유지한다.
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
- 숫자는 참고값이다. 자연 비율을 깨면서까지 덮임률을 올리지 않는다.

## 15. 자동화 가능 항목과 스크립트화 방안

원칙: 스크립트는 기본 미리보기(dry-run)로 돌리고, 실제 쓰기는 명시 옵션으로만 한다. 삭제·덮어쓰기 전에 백업 위치와 대상 목록을 보여준다. 실행은 `tools/*.py` + `.bat.txt` 런처(사용자가 `.txt`를 지워 `.bat`로 바꿔 실행) 방식을 쓴다. Python 3만으로 동작하게 하고 Pillow는 선택 의존성으로 둔다.

| 항목 | 자동화 수준 | 방안 |
|---|---|---|
| 측면 정렬 검사 | 가능 (구현됨) | `tools/check_east_alignment.py` + `check_east_alignment.bat.txt`. 상체 덮임률 포함, 예외 목록 반영, 보고서·CSV 출력 |
| 점검 후보 선정 | 가능 | 검사 CSV에서 상체 덮임률 낮은 순으로 통과·삭제·이미 보여준 것을 제외해 다음 3개 출력 |
| 개별 프리뷰 재생성 | 가능 | 텍스처+Thin 몸통·머리 합성 스크립트. 없는 프리뷰만 만들거나 전체 재생성, 수정본은 `-vN` 파일명으로 출력 |
| 워크샵 프리뷰 재생성 | 가능 | 가로 9×세로 3 배치로 전 시트 재생성해 `About/`에 직접 출력, 헤어 시트 포함, 1MB 초과 시 경고 |
| About Preview.png 격자 | 가능 | 아이콘+헤어 south를 좁은 간격 격자로 재배치 |
| 라벨·번역 검사 | 가능 | Def 라벨이 영어인지, 한국어·영어 DefInjected 항목이 빠짐없는지 검사하고 누락 목록 출력. 자동 수정은 미리보기 후 적용 |
| Def 공통 항목 검사 | 가능 | 하위 Def에 공통 필드가 있으면 목록 출력 |
| 텍스처 규격 검사 | 가능 | 파일명 규칙, Thin 접미사, 256 크기, 아이콘 존재, Def 경로와 실제 파일 대조, 텍스처만 있고 Def 없는 항목·그 반대 탐지 |
| 중복 이미지 탐지 | 가능 | 원본 이미지 해시·유사도로 이미 만든 것·중복 제외 후보 표시 (최종 판단은 사람) |
| 통과 등록 | 반자동 | 사용자가 통과시킨 이름만 인자로 받아 예외 목록에 중복 없이 추가. 자동 통과 판정은 하지 않는다 |
| 아이템 삭제 | 반자동 | Def·텍스처·프리뷰·워크샵 칸·문서 언급을 목록으로 보여준 뒤 확인받고 제거, 이름 검색 0건 검증 |
| 버전·CHANGELOG 대조 | 가능 | 커밋 수와 About modVersion PATCH, CHANGELOG 첫 항목 일치 검사. 커밋 자체는 사용자가 한다 |
| Steam 프리뷰 등록 | 반자동 | 브라우저로 교체·추가 후 최종 장수·순서 확인. 로그인은 사용자가 한다 |
| 새 옷 그림 제작 | 반자동 | 샘플 시트 1장 생성→배경 제거→좌표 정렬까지 보조 가능하나, 닮음·예쁨·비율 판단은 사용자 확인이 필요하다 |
| 통과 여부 판단 | 불가 | 미적 판단이라 자동화하지 않는다. 검사는 후보를 좁히는 용도까지만 쓴다 |

우선순위 제안: (1) 프리뷰 3종 재생성 스크립트 통합, (2) 라벨·Def·텍스처 규격 검사 통합, (3) 점검 후보 선정+통과 등록 보조. 정렬 검사는 이미 있으므로 임계값만 Thin 기준으로 재조정하면 된다.

## 17. 전체 레시피 일괄 등록과 Bill 반복 정책 (2026-12-25)

- 전체 등록은 Lilly-Clothes 소유 의류·헤드웨어의 자동 RecipeDef를 전용 재봉 작업대에 활성화하고, 이후 로드된 모든 지도(`Current.Game.Maps`)에서 건설되어 배치된 플레이어 소유 `LillyClothes_TailoringBench`마다 없는 Bill을 생성한다.
- Bill 존재 여부는 각 작업대의 `BillStack.Bills`에서 같은 RecipeDef를 기준으로 검사한다. 동일 RecipeDef Bill이 이미 있으면 중복 생성하지 않고, 기존 Bill의 반복 모드·수량·재료 필터·보관 설정은 변경하지 않는다.
- 신규 Bill에는 모드 옵션 `BulkRecipeBillMode`, `BulkRecipeBillCount`, `BulkRecipeBillIncludeEquipped`를 기본값으로 적용한다. `BulkRecipeBillIncludeEquipped`는 바닐라 `Bill_Production.includeEquipped`에 연결하며, 신규 Bill 생성 또는 기존 Bill 제거 후 재등록할 때만 설정한다. 옵션 변경이나 세이브 로드 시 기존 Bill을 순회·수정하는 코드를 추가하지 않는다. 기존 Bill의 `includeEquipped`, 반복 모드·목표/반복 수량·재료 필터·품질·저장 설정은 각각 개별 상태로 보존한다. 켜면 폰이 착용·장비하거나 직접 소지한 제품도 `RecipeWorkerCounter`의 목표 수량 계산에 포함한다. TargetCount는 해당 지도 완성품 수 기준이며, RepeatCount는 제작 반복 횟수, Forever는 무한 반복이다. `RecipeWorkerCounter.CanCountProducts`가 false인 레시피는 신규 Bill에 한해 같은 설정 수량의 RepeatCount로 대체한다.
- vanilla `BillStack.MaxCount`(15)는 기본 Add Bill 버튼 노출 조건으로만 사용된다. 자동 등록으로 Bill 수가 이를 넘을 수 있으므로 `BillStack_AddBillLimitPatch`는 Lilly-Clothes 전용 작업대의 Add Bill 버튼만 계속 표시한다. 다른 모드 작업대의 vanilla 동작은 변경하지 않는다.
- 표준 `BillUtility.MakeNewBill`를 통해 사용자가 새로 추가하는 Lilly-Clothes Bill에도 `BulkRecipeBillPolicyPatch`가 정책을 적용한다. 복사·붙여넣기 Bill과 이미 존재하는 Bill은 변경하지 않는다.
- 전체 등록 버튼은 기존 Bill을 유지하고 누락 Bill만 추가한다. 별도로 `Building.GetGizmos` postfix가 각 플레이어 소유 Lilly-Clothes 재봉 작업대에 **이 작업대 의상 레시피 재등록** 명령을 제공한다. 이 명령은 해당 작업대의 Lilly-Clothes 소유 RecipeDef에 연결된 모든 기존 Bill을 `BillStack.Delete`로 제거하고, 현재 `recipeUsers`에서 활성인 레시피만 한 번씩 재생성한다. 비활성(체크 해제) 레시피의 오래된 Bill도 삭제 대상에 포함한다. 다른 모드 RecipeDef 및 다른 작업대는 건드리지 않는다.
- 작업대 재등록은 기존 Lilly-Clothes Bill의 세부 설정을 의도적으로 초기화하므로 `Dialog_MessageBox.CreateConfirmation`으로 사전 확인을 받는다. 새 Bill에는 현재 반복 정책 및 `includeEquipped` 기본값을 적용한다. 재등록하지 않는 한 기존 Bill의 `includeEquipped` 값은 유지한다.
- 결과 보고에는 RecipeDef 활성화 수, 발견한 작업대 수, 신규 Bill 수, 기존 Bill 수, TargetCount 대체 수, 미지원 Bill 수를 구분한다. 작업대를 새로 건설한 뒤에는 전체 등록 버튼을 다시 눌러 누락된 Bill을 추가한다.

- 기본 몸체 숨김 Harmony 패치는 `PawnRenderNodeWorker_Body.CanDrawNow`에 적용된다. RimWorld 1.7의 `PawnRenderNodeWorker_Apparel_Body`는 이를 상속하고 base 메서드를 호출하므로 Postfix에서 `PawnRenderNode_Apparel` 노드는 반드시 제외한다. 그렇지 않으면 몸체 숨김 설정이 착용 의상 렌더링까지 차단한다.
## 16. 헤어 좌표 오류 기록 (FlowerTwinCurlHair, 2026-12-25)

- 헤어 전체 bbox 중심을 캔버스 중심에 맞추면 안 된다. 꽃 장식·트윈 컬처럼 좌우 비대칭인 헤어는 bbox 중심과 머리 돔 중심이 달라 돔이 얼굴에서 틀어진다. 정렬 기준은 머리 돔/얼굴 중심이다.
- south/north/east는 방향마다 좌표가 다르다. 같은 배율·같은 중심으로 일괄 처리하지 말고 방향별로 확인한다. east는 뒤통수(좌측) 외곽선 기준이다.
- 개별 프리뷰 576x288은 옛 576x576을 잘라 만들지 말고 처음부터 패널 y=0으로 직접 만든다. 잘라 만들면 전체가 위로 밀린다.


## Per-apparel dye configuration

- Dye permission is stored in `LillyClothesSettings.ColorableApparelDefNames` by apparel `defName`.
- Coloring is disabled by default. The Framework host captures original `CompColorable` properties and restores or removes them according to the per-Def allow-list after normal apparel settings are applied.
- The legacy `RemoveCompColorable` value is read only for one-time migration: old saves with the global option disabled migrate all currently loaded Lilly-Clothes apparel into the allow-list; old default-disabled saves remain disabled.
- `ApparelColorSettingsWindow` is the dedicated UI for per-Def toggles, search, and bulk allow/disable. Changes affect newly created Thing instances; do not claim that existing ThingComp instances are retroactively changed.
- Keep the Framework host's enabled features at `EquipmentSettingsFeatures.Apparel | EquipmentSettingsFeatures.ApparelAppearance` so existing preset-specific base-body hiding and ingredient-color settings remain available.
- Before applying Framework profiles, force each profile's legacy `RemoveCompColorable` field to false. The host then applies the per-Def allow-list after Framework settings. Do not remove `ApparelAppearance` from the enabled feature set merely to avoid its old color-removal field; that would also remove unrelated appearance controls.

## 악세사리 레이어 규칙 (2026-12-26 사용자 지시)
- Lilly-Clothes 소유 모자·머리 악세사리는 모두 `LillyClothes_Layer_Overhead`를 사용한다. Def 경로는 `Defs/Apparel/Apparel_Layers.xml`, 기본 지정은 `Defs/Apparel/Apparel_Base.xml`의 `LillyClothes_HeadwearBase`에서 관리한다.
- `LillyClothes_Layer_Overhead`는 바닐라 Overhead(drawOrder 400) 바로 다음인 drawOrder 401이며, 악세사리 카테고리로 분류한다. 바닐라 `Overhead`는 다른 모드 호환성을 위해 그대로 둔다.
- `Source/Patches/ApparelGraphicRecordGetterBodyTypeSuffixPatch.cs`의 Harmony Prefix는 마지막 레이어가 정확히 `LillyClothes_Layer_Overhead`인 의류에만 적용한다. 원본 `apparel.WornGraphicPath`를 직접 사용해 `_Thin` 등 체형 접미사를 붙이지 않는다. 이 레이어를 사용하는 의상은 체형별 그래픽 파일 없이 방향별 기본 경로를 공유한다.
- 기본 몸체 숨김 기능도 `LillyClothes_Layer_Overhead`를 머리 장식 레이어로 취급해 착용 시 몸체 렌더 노드를 숨기지 않는다.
- 안경·마스크 악세사리: `EyeCover` 레이어 사용.
- 목 장식(초커·목걸이·넥타이)은 `LillyClothes_NeckAccessoryBase`를 상속한다. 이 베이스에서 악세사리 카테고리, `LillyClothes_Layer_Belt`, `Neck` 부위를 한 번만 지정하므로 개별 Def는 부모만 지정한다.
- 목 이외의 의류 장식품은 종류에 맞는 베이스를 사용하고, `LillyClothes_Layer_Belt`와 `bodyPartGroups`를 장식 부위(벨트=Waist, 가슴 브로치=Torso 등)에 맞게 별도 지정한다.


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


## Runtime texture reload

- The **Reload mod textures** button is in the third management-tools column of the main Mod Options screen. It is intended for replacing or adding PNG files and previewing the new appearance without restarting the current game session.
- The action runs through `LongEventHandler.QueueLongEvent` synchronously on the Unity main thread. It clears and reloads only this mod's `Texture2D` content holder, then clears the shared `GraphicDatabase` lookup cache. RimWorld's content loader rescans the mod's texture paths during the reload.
- It invalidates each Lilly-Clothes-owned `ThingDef.graphicData` cache using `GraphicData.CopyFrom(self)`, refreshes the Def's graphic and stored BuildableDef icon/material caches, then calls `PawnRenderer.SetAllGraphicsDirty()` for spawned pawns on every loaded map.
- Do **not** replace this operation with `ModContentPack.ReloadContent(false)`: that method reloads additional content and calls `ModAssemblyHandler.ReloadAll()` for DLL assemblies.
- The button does not reload XML Defs, translations/strings, C# code or assemblies, audio clips, or asset bundles. Changes to those files still require a game restart. A failed per-Def icon refresh is logged and counted without stopping the remaining Def refreshes.
