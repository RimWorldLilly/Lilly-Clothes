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
- 전용 작업대는 레시피 허용 목록(`ThingDef.recipeMaker.recipeUsers` 또는 명시적 `RecipeDef.recipeUsers`)과 폰의 자동 작업 연결(`WorkGiverDef.workType`·`fixedBillGiverDefs`)을 모두 조사·설정한다. Bills UI가 표시되는 것만으로 WorkType 작업 스케줄 연결이 완료된 것으로 간주하지 않는다.
- C# 코드 또는 외부 프레임워크의 필요 여부

이 항목을 AI가 임의로 확정하지 않는다. 근거가 충분한 기술적 세부사항은 조사 후 제안하고, 콘텐츠·밸런스 결정은 사용자 확정 사항으로 관리한다.

## 3. 참고 텍스처 및 아트 제작 규칙

기준 저장소 경로:

- https://github.com/RimWorldLilly/LillyDress/tree/main/Textures/body

의상 이미지 생성 또는 편집 전에는 [rimworld-apparel-art 스킬](.agents/skills/rimworld-apparel-art/SKILL.md)을 읽는다. 실제 헤어스타일 이미지 제작 전에는 [rimworld-hairstyle-art 스킬](.agents/skills/rimworld-hairstyle-art/SKILL.md)을 읽는다.

특히 다음을 지킨다.

- 참고 폴더의 실제 파일 목록을 확인한다. 파일명, 이미지 크기, 알파 채널, 투명 영역, 방향, 체형별 변형을 조사한다.
- 확인하지 않은 해상도, 원점, 피벗, 기준선, 팔·다리 위치를 추측하지 않는다.
- 원본 머리·몸체 이미지는 수정하지 않는다. 별도 승인 전까지 새 모드의 의상 텍스처에 폰 몸체를 합쳐 넣지 않는다.
- 의상은 투명 배경의 착용 오버레이로 제작하고, 기준 폰 이미지와 합성하여 정렬을 확인한다.
- 최종 의상 PNG의 캔버스 가로·세로는 각각 192px 이하여야 한다. 방향별 파일에도 각각 적용하며 192px를 초과하는 아틀라스나 단일 이미지를 배포하지 않는다.
- 해상도 기본값은 방향 텍스처 128px, 아이콘 192px이다. +32px(방향 160px, 아이콘 224px)는 치마 앞단 등 길이가 부족할 때만 예외적으로 허용하며, 무조건 크게 만들지 않는다 (2026-12-25 사용자 지시). 예외 적용 시에만 위 192px 상한 규칙보다 우선한다.
- 픽셀 아트의 선명한 경계와 원본의 픽셀 밀도를 유지한다. 부드러운 리사이즈, 안티앨리어싱, 흐림 효과를 임의로 적용하지 않는다.
- 여러 체형을 지원한다고 선언하기 전에 실제 기준 이미지 전부에 합성 검사를 수행한다.
- 정면·후면·측면 및 게임의 실제 회전 방향을 확인한다. 방향 파일의 수와 서픽스는 RimWorld 1.7의 실제 그래픽 로딩 규칙과 프로젝트 Def를 확인한 뒤 결정한다.
- 텍스처 기준 자료에 접근하지 못하면 이를 명시하고, 정확한 텍스처 제작이 완료된 것처럼 보고하지 않는다.

## 4. 프로젝트 파일과 구조

현재 실제 Def 기반 구조는 `Defs/Apparel/Apparel_Base.xml`, `Defs/Apparel/Apparel_Layers.xml`, `Defs/Hair/Hair_Base.xml`, `Defs/Buildings/Building_LillyClothes.xml`이며, `Patches/WorkGivers/DoBillsMakeApparel.xml`은 전용 작업대를 바닐라 재봉 WorkGiver에 연결한다. 실제 헤어스타일 제작 지침은 `.agents/skills/rimworld-hairstyle-art/SKILL.md`에 둔다. 구체 의상 Def와 텍스처는 `Defs/Apparel/` 및 `Textures/Apparel/` 아래에 있으며, 한국어·영어 번역은 `Languages/`에 있다. 기본 몸체 렌더링 숨김은 `Source/Patches/PawnRenderNodeWorkerBodyPatch.cs`의 Harmony 패치로 구현되어 있고 프로젝트는 `Source/LillyClothes.csproj`, 루트 `Build.bat`, `.github/workflows/build.yml`을 사용한다. 게임 내 착용 및 Bills UI 테스트는 별도 실행이 필요하다.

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
- 공통 색상/렌더링도 이 부모 Def에서 관리한다. 원본 텍스처 색상을 유지하도록 `CompColorable`을 포함하고, `ColorGenerator_Options`의 단일 선택지를 RGBA(1,1,1,1)로 고정한다. `graphicData`는 `Graphic_Multi`, `Cutout`, 흰색 `color`를 공통 설정한다. Stuff 색조를 의도하지 않는 의상·헤드웨어의 구체 Def에 이 항목을 중복 작성하거나 다른 색으로 재정의하지 않는다.
- **공통 항목은 하위 Def에 작성하지 않는다.** costStuffCount, stuffCategories, statBases(MaxHitPoints·WorkToMake·Mass), graphicClass·shaderType·graphicData color, colorGenerator, comps의 공통 색상 컴포넌트, recipeMaker, bodyPartGroups, layers, shellRenderedBehindHead, description(의상은 ClothingBase, 헤드웨어는 HeadwearBase의 공통 설명)은 베이스(EquipmentBase/ClothingBase/HeadwearBase/HairBase)에서만 관리한다. 구체 Def에는 defName, label, texPath, apparel/wornGraphicPath만 쓴다. 아이템별로 정말 다른 값이 필요할 때만 예외로 재정의하고 그 이유를 남긴다.
- RimWorld 1.7은 `ThingDef.recipeMaker`에서 `Make_<defName>` 형식의 제작법을 자동 생성한다. 공통 Def의 `recipeMaker.recipeUsers Inherit="False"`는 `LillyClothes_TailoringBench`만 지정하므로 의상과 헤드웨어의 자동 제작법은 모두 전용 작업대에만 표시된다. 새 의상을 추가할 때 별도 RecipeDef를 중복 작성하지 말고 이 상속을 유지한다.
- `LillyClothes_HeadwearBase`는 `LillyClothes_EquipmentBase`를 상속한다. 기본 적용 부위는 머리 전체인 `FullHead`, 레이어는 `Overhead`다.
- `LillyClothes_ClothingBase`는 `LillyClothes_EquipmentBase`를 상속한다. 머리부터 발까지 기본 인체 전체를 덮는 `bodyPartGroups`와 `LillyClothes_Layer_Outer`를 제공한다. RimWorld 1.7 Core의 유효한 인체 그룹(`FullHead`, `Neck`, `Torso`, `Shoulders`, `Arms`, `Hands`, `LeftHand`, `RightHand`, `Waist`, `Legs`, `Feet`)만 사용하며, 존재가 확인되지 않은 `MiddleFingers`는 사용하지 않는다. 개별 아이템에서 별도 부위 목록을 추가할 경우 XML 상속 규칙상 부모 목록에 항목이 추가될 수 있으므로 의도적인 전체 재정의가 필요하면 `Inherit="False"`를 명시한다.
- `LillyClothes_HairBase`는 `HairDef`를 부모로 하는 실제 헤어스타일 전용 추상 Def다. RimWorld 1.7의 `HairDef`는 `StyleItemDef` 계층이며 `ThingDef` 또는 `Apparel`이 아니다. 공통 기본값은 `<styleGender>Any</styleGender>`이고, 구체 헤어 Def에서 필요에 따라 `Female` 또는 `Male` 등으로 재정의한다. 구체 헤어 Def는 `label`, `texPath` 및 필요한 스타일 태그를 직접 지정한다. 헤어스타일은 폰의 스타일 정의이므로 인벤토리 장비·제작 레시피·재봉 작업대와 연결하지 않는다. 구체 헤어스타일은 `Defs/Hair/General/Hair_<Name>.xml`과 `Textures/Hair/General/<Name>/`에 있으며, 2026-12-25 기준 가슴 길이 11종(긴 생머리, 긴 웨이브, 트윈테일, 포니테일, 히메컷, 긴 곱슬, 옆가르마 긴 머리, 반묶음 긴 머리, 낮은 트윈테일, 사이드 포니테일 컬, 양갈래 번 컬)이 있다. 헤어는 가슴까지 내려오는 길이만 제작한다.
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
- 헤어스타일에는 의상의 192×192px 제한, `_Female` 접미사, Apparel 레이어, 제작 작업대, recipeMaker를 적용하지 않는다. 캔버스는 RimWorld Core 헤어 텍스처와 게임 렌더링을 비교해 정한다.
- 구체 헤어스타일 10종이 추가되어 있으며 전부 가슴 길이, 중립 명암 텍스처, styleGender Any(베이스 기본값), styleTags 없음이다. 한국어·영어 라벨은 `Languages/<언어>/DefInjected/HairDef/HairDef.xml`에 있다.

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
- 일반 의상은 초기 단계에서 `Thin`만 지원한다. 필요한 체형별 파일은 `<ItemName>_Thin_<Direction>.png` 형식으로 만든다. `Male`, `Fat`, `Hulk`, `Female` 등 다른 변형은 사용자가 지원 범위를 확장하기 전까지 만들지 않는다.
- 모자·헤드기어 등 머리 장식품은 성별·체형별 파일을 만들지 않고 `_east`, `_north`, `_south` 방향별 그래픽만 준비한다. 기본 `<ItemName>.png` 인벤토리 아이콘은 별도 필수다.
- Def 파일은 `Apparel_<ItemName>.xml`을 기본으로 하고, Defs와 Textures 경로는 `<Category>/<Set>` 구조를 대응시킨다.
- 예시: `Defs/Apparel/Modern/Office/Apparel_OfficeBlouse01.xml`, `Textures/Apparel/Modern/Office/OfficeBlouse01.png`, `OfficeBlouse01_east.png`, `OfficeBlouse01_Thin_north.png`.
- 별도 구도의 아이콘 파일을 둘 경우에는 `graphicData.texPath`가 실제 아이콘 경로를 명시적으로 가리켜야 한다. 기존 패턴에 없는 `_Icon` 접미사나 자동 탐색 동작을 임의로 가정하지 않는다.
- 아이콘·방향·체형별 PNG도 각각 가로·세로 192px 제한을 지킨다.
- 파일명 stem, 접미사, 대소문자 및 XML 경로가 모두 일치하는지 검사한다. 파일이 존재한다는 사실만으로 게임에서 자동 연결된다고 가정하지 않는다.

### 제작 완료 체크

- [ ] 모든 의상 아이템에 인벤토리 아이콘이 있다.
- [ ] `graphicData.texPath`와 `apparel.wornGraphicPath`의 실제 경로를 확인했다.
- [ ] 아이콘 및 방향별 파일이 같은 아이템 stem 규칙을 따른다.
- [ ] 필요한 체형별 접미사와 파일이 실제 지원 대상과 일치한다.
- [ ] 아이콘을 포함한 모든 PNG의 가로·세로가 각각 192px 이하다.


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
- 옷 하나를 만들 때마다 정면·후면·측면 미리보기를 `docs/previews/<ItemName>.png`로 등록한다. 미리보기는 576x576 정사각형, 정·후·측면을 세로 패널로 나란히 배치하고, 파일당 1MB 미만으로 한다. 한 장으로 모자라면 여러 장으로 나눈다.
- 창작마당 프리뷰 이미지에는 등록된 모든 옷을 다 보여준다. 프리뷰는 576x576 정사각형, 옷 한 벌당 64x192 세로 칸(정면·후면·측면을 세로로 배치), 파일당 1MB 미만, 한 장으로 모자라면 여러 장으로 나눈다. 옷을 추가할 때마다 프리뷰를 갱신해 같이 커밋한다.
- 치마는 부채꼴로 퍼지되 굴곡 없이 직선으로 퍼진다. 등허리부터 치마단까지 곡선·불룩함 없이 직선 실루엣을 유지한다.
- 원본 디자인에 모자가 있으면 모자는 별도 헤드웨어 아이템으로 구현한다.
- 부풀리거나 키울 때 복사-붙여넣기로 패턴을 중복시키지 않는다. 다시 그리거나 자연스럽게 변형한다.
- 픽셀 변형(왜곡)으로 치마가 잘리면 조작하지 말고 다시 그린다.
- 측면은 실제 사람 허리 기준으로 그리지 않는다. 허리 곡선 없는 짧고 두꺼운 통형 몸통 기준.
- 치마단 등 디자인은 정면 버전을 기준으로 모든 방향을 일치시킨다.
- 측면 텍스처는 기본으로 시계방향 10도 기울여 배치한다.
- 측면(east)을 그릴 때 치마 앞단을 강제로 들어 올리지 않는다. 앞단은 자연스럽게 떨어지게 그린다 (2026-12-25 사용자 지시). 해상도 기본은 방향 128px/아이콘 192px이며, +32px(160/224)는 치마 앞단 등 길이가 부족할 때만 예외적으로 허용한다. 무조건 크게 만들지 말고, 길이가 부족한 경우에만 앞단을 억지로 올리는 대신 캔버스를 키워 자연스러운 길이로 그린다.


## 12. 전신 의상 및 머리 전체 커버리지 결정 (2026-12-24)

- `LillyClothes_HeadwearBase`는 `FullHead`와 `Overhead`를 사용한다. Overhead 전역 drawOrder는 변경하지 않는다.
- `LillyClothes_ClothingBase`는 머리부터 발까지 Core의 유효한 인체 BodyPartGroupDef 전체를 포함한다: `FullHead`, `Neck`, `Torso`, `Shoulders`, `Arms`, `Hands`, `LeftHand`, `RightHand`, `Waist`, `Legs`, `Feet`.
- `MiddleFingers`는 RimWorld 1.7 Core의 `BodyPartGroups.xml`에서 확인되지 않아 제거한다.
- 개별 의상 Def의 bodyPartGroups 자식 목록은 XML 상속 시 부모 목록에 추가되므로, 부모 커버리지를 줄이는 재정의가 필요하면 `Inherit="False"`를 명시해야 한다.


## 13. 공통 의상 제작 및 스탯 설정 (2026-12-25)

- LillyClothes_EquipmentBase의 statBases에는 `<Beauty>0</Beauty>`를 지정한다. 바닥에 놓인 의상·헤드웨어가 방의 환경 미관을 낮추지 않도록 공통 부모에서 관리하며 개별 자식 Def마다 중복 설정하지 않는다.
- 제작·스탯 옵션은 개별 의상별 설정이 아니라 LillyClothes_EquipmentBase를 상속하는 현재 모드의 모든 ThingDef 의류에 공통 적용한다. 헤드웨어는 Apparel ThingDef이므로 포함하고 HairDef 헤어스타일은 제외한다.
- 설정 데이터는 Source/LillyClothesSettings.cs와 Source/Settings/의 ApparelCostSetting, ApparelStatValueSetting에 둔다.
- Def 및 자동 생성 레시피 적용은 Source/Generation/LillyClothesApparelSettingsApplier.cs에서 수행한다. 기본 Def 값 스냅샷을 유지해 사용자 지정 설정을 끄면 기존 XML Def 값으로 복원한다.
- 사용자 지정 재료 구성은 기존 고정 재료와 Stuff 요구사항을 단순히 추가하는 기능이 아니라 기존 재료 요구사항 전체를 대체한다. Stuff 카테고리 목록이 비어 있거나 Stuff 사용이 꺼지면 Stuff 재료가 요구되지 않는다. 고정 재료 목록도 비어 있으면 무재료 제작법이 된다.
- 고정 재료 선택 UI는 3열 고정 구조다. 왼쪽 열은 ThingCategoryDef 카테고리, 가운데 열은 ModContentPack 출처 모드, 오른쪽 열은 두 필터에 일치하는 ThingDef 재료 항목이다. 재료 목록은 선택된 항목도 숨기지 않으며, 각 행의 체크박스로 고정 재료 등록·해제를 즉시 처리하고 같은 행의 수량 입력으로 Count를 편집한다. 카테고리 변경 시 모드 필터는 전체로 초기화한다. 기존 저장 데이터의 defName과 Count는 유지한다.
- 레시피 등록 탭은 현재 모드의 의류·헤드웨어를 96×96 Def 아이콘 타일 그리드로 표시하고, 각 타일에서 등록 여부를 개별 변경한다. DisabledRecipeApparelDefNames에는 제외할 defName만 저장한다. 신규 의상 Def는 기본 등록되며, 선택 해제한 아이템의 자동 RecipeDef.recipeUsers만 비워 전용 작업대에서 숨긴다. 선택 복구 시 원본 RecipeMakerProperties.recipeUsers를 다시 복사한다.
- 전용 작업대의 자동 재봉 연결은 `Patches/WorkGivers/DoBillsMakeApparel.xml`이 담당한다. 바닐라 `DoBillsMakeApparel`의 `workType`은 `Tailoring`이며 `fixedBillGiverDefs`에 `LillyClothes_TailoringBench`를 추가한다. `recipeMaker.recipeUsers`는 Bills의 레시피 사용 가능 여부만 처리하므로 자동 폰 작업을 위해 두 연결을 모두 유지한다.
- 스탯 설정의 카테고리·모드 필터 목록은 각 항목의 Rect 높이 32px, 행 간격 34px를 사용한다. Widgets.Label의 내부 여백으로 글자가 잘리지 않도록 항목 높이를 유지한다.
- 제작 결과 수량·작업량·재료 구성을 각 자식 Def에 적용한 뒤 RecipeDefGenerator.SetIngredients로 자동 생성 레시피를 갱신하고, 작업대의 allRecipesCached를 초기화한다.
- 이미 ResolveReferences가 끝난 RecipeDef를 런타임에 수정할 때는 SetIngredients 및 defaultIngredientFilter 갱신 후 RecipeDef.ResolveReferences()를 다시 호출한다. 특히 maker의 defaultIngredientFilter가 null이면 ResolveReferences가 fixedIngredientFilter에서 기본 필터를 재구성하므로 null 상태로 두지 않는다.
- 스탯 UI는 StatCategoryDef 목록, 정의 모드(ModContentPack) 목록, StatDef 편집의 3열 구조다. 카테고리와 모드 필터는 독립적으로 적용되며 검색 조건과 교집합으로 스탯 목록을 만든다.
- 상단 창 전환은 RimWorld 기본 TabDrawer/TabRecord를 사용한다. UI는 Source/UI/ApparelSettingsWindow.cs에서 제작 설정·레시피 등록·스탯 설정 탭을 제공한다.
- 스탯은 Stat Base (ThingDef.statBases), Factor (전용 DefModExtension 및 StatWorker.GetValueUnfinalized Harmony postfix), Offset (ThingDef.equippedStatOffsets)로 구분한다. 모든 항목은 기본 비활성화다.
- Stat Factor와 Offset은 사용자가 켠 경우 착용 폰의 능력치를 바꾸므로 기본 비활성화 정책을 유지한다. 프로젝트의 외형 꾸미기 목적과 README의 설명을 함께 갱신한다.
