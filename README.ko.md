# Lilly-Clothes

RimWorld 1.7용 현대 여성 의상 및 외형 꾸미기 모드입니다.

## 개발 목표

현대적인 여성 의상으로 폰의 외형을 꾸미는 것이 목적입니다. 기본 설정에서는 전투력이나 생존 성능 보너스를 제공하지 않습니다. 모드 옵션에서 공통 Stat Base, Factor, Offset을 사용자가 직접 활성화할 수 있으며 기본값은 모두 비활성화입니다. 의상은 프로젝트 전용 착용 레이어를 사용합니다.

## 체형 및 머리 기준 이미지

일반 의상 정렬 기준은 이 저장소의 `docs/body-reference/`에 있습니다.

- `docs/body-reference/Naked_Thin_south.png`
- `docs/body-reference/Naked_Thin_north.png`
- `docs/body-reference/Naked_Thin_east.png`

실제 PNG의 픽셀 크기, 투명 영역 및 기준 좌표를 확인한 뒤 의상 오버레이를 제작합니다. 확인되지 않은 크기나 오프셋을 추측하지 않습니다.

기준 텍스처는 정렬과 착용 형태를 확인하는 참조 자료입니다. 별도 결정 없이 기준 폰 텍스처 자체를 새 모드에 복사하거나 수정하지 않습니다.

## 현재 개발 상태

- RimWorld 1.7을 대상으로 합니다.
- 현대 여성 의상 추가가 핵심 범위입니다.
- 아이템 Def와 그래픽은 XML 및 이미지 텍스처로 구성합니다. 기본 몸체 렌더링 숨김은 `Source/Patches/PawnRenderNodeWorkerBodyPatch.cs`의 Harmony 패치가 담당합니다.
- 일반 의상은 Thin 체형만 지원합니다. 다른 체형에서의 렌더링 형태는 확인 전까지 추정하지 않습니다.
- 의상 착용 방향 PNG와 인벤토리 아이콘은 각각 정확히 256×256px입니다.
- 모든 의류형 장비는 `LillyClothes_EquipmentBase`를 공통 부모로 하며, 일반 의상·헤드웨어는 각각 `LillyClothes_ClothingBase`·`LillyClothes_HeadwearBase`를 상속합니다.
- 기준 몸체 이미지와 머리 정렬 자료는 `docs/body-reference/`에 있습니다.
- 의상 및 헤드웨어 추가·수정 이력은 [CHANGELOG.txt](CHANGELOG.txt)에 기록합니다. 이 README에는 날짜별 아이템 이름 목록이나 누적 개수를 복제하지 않습니다.
- 게임 내 착용 및 Bills UI 테스트는 별도 검증 단계이며, 실행하지 않은 테스트는 완료로 표시하지 않습니다.
## 모드 옵션 메인 화면

메인 모드 옵션은 좌우 2열로 구성됩니다. 왼쪽에는 기본 몸체 표시와 일반 로그 설정, 오른쪽에는 신규 Bill 반복 정책과 장착품 포함 설정을 배치합니다. 전체 레시피 등록 및 의상 설정 창 버튼은 두 열 아래에 유지합니다.

## Lilly Framework 공통 의상 설정

공통 의상 설정 창은 필수 의존성 [Lilly Framework](https://github.com/RimWorldLilly/Lilly-Framework)의 `EquipmentSettingsWindow`를 사용합니다. **적용 대상**은 좌우 분할 패널이 아닌 Framework 공통 탭으로 제공되며, 같은 전체 너비 화면에서 대상 선택 탭과 의상 설정 탭을 전환합니다. Stats는 독립 탭에 배치되며 General, Thing Categories, Trade Tags, Crafting Materials, Crafting Options, Recipe Worktables, Apparel Tags, Body Parts, Apparel Layers, Apparel Appearance 탭을 제공합니다. 기존 프리셋·대상 할당·분류·스탯·탭/목록/공통 스탯 템플릿은 첫 실행 시 Framework 프리셋 라이브러리로 자동 이관됩니다.

적용 대상 카테고리는 `의류 > Lilly-Clothes > 의류/악세사리`로 세분화됩니다. 의류·상의·하의는 의류, 모자·머리 장식과 옷 장식품·안경·마스크·귀걸이는 악세사리로 분류되며, 런타임 적용 후에도 하위 카테고리가 유지되고 저장고 카테고리 하위 항목과 캐시가 갱신됩니다.

## 의류 Def 프리셋 및 적용대상

모드 옵션의 **의류 프리셋 관리** 창은 Lilly-Clothes가 소유한 의류·헤드웨어 `ThingDef`만 선택해 원본 Def를 직접 수정합니다. 새 의류 Def를 만들거나 원본 의류를 복제하지 않으며, HairDef 헤어스타일과 다른 모드의 의류는 적용대상에 포함하지 않습니다.

- **프리셋 관리**: 분류 추가·이름 변경·삭제, 프리셋 추가·이름 변경·설명 편집·복제·삭제, 기본 프리셋 지정 기능을 제공합니다. 프리셋 설명은 목록 검색에도 사용됩니다.
- **적용대상**: 현재 Lilly-Clothes의 Apparel Def를 아이콘 목록으로 표시합니다. 검색·다중 선택 상태는 프리셋별 설정으로 저장되어 창을 닫았다 다시 열어도 유지됩니다. 검색 결과 전체 선택/해제, 현재 프리셋 지정 및 적용 프리셋 확인을 지원합니다. 신규 의류는 기본 프리셋에 자동 연결됩니다.
- **일반 설정**: 설명, 표시 이름 접미사, 최대 중첩 수를 프리셋별로 조절합니다. DefName 접두사와 장비 복제 동작은 기존 Def 직접 수정 방식에 해당하지 않아 제공하지 않습니다.
- **스탯**: StatDef별 Base / Factor / Offset을 각각 원본 유지, 값 지정, 원본 제거로 설정합니다. 필요하면 원본 스탯 전체를 먼저 제거하고 지정한 값만 적용할 수 있습니다. 비교 Def 선택, 공통 스탯 템플릿 저장·불러오기·복사·붙여넣기를 지원합니다.
- **ThingCategory 및 태그**: 모든 Lilly-Clothes 의류·헤드웨어는 기본적으로 `물건 > 의류 > Lilly-Clothes > 의류/악세사리`에 자동 분류됩니다. 프리셋별로 원본 분류 유지, 선택 분류로 교체, 또는 전용 분류 사용을 선택할 수 있습니다. Trade Tags와 Apparel Tags도 검색·모드별 그룹에서 다중 선택하며 원본 교체 또는 기존 항목에 추가할 수 있습니다.
- **제작 재료 및 Stuff**: 고정 재료와 수량, Stuff 사용 여부·수량·허용 StuffCategory를 프리셋마다 설정합니다. 직접 구성한 고정 재료 목록이 비어 있으면 고정 재료를 요구하지 않습니다.
- **제작 옵션 및 작업대**: 제작 결과 수량, 작업량과 레시피 제작대 허용 목록을 설정합니다. 레시피 제작대는 원본 유지, 선택 작업대 추가, 선택 작업대로 교체, 레시피 없음 중 선택합니다.
- **의류 속성**: BodyPartGroupDef 및 ApparelLayerDef 목록을 교체할 수 있습니다. 커스텀 ApparelLayerDef를 런타임 등록하고, 선택한 마지막 레이어의 프리셋별 drawOrder를 재정의할 수 있습니다.
- **탭·목록 템플릿**: 각 편집 탭의 설정과 태그·Def 선택 목록을 저장·불러오기·복사·붙여넣기할 수 있습니다. 적용대상 선택 목록도 이름을 붙여 저장할 수 있습니다.
- **전체 설정 백업**: 분류, 프리셋, 적용대상 연결, 목록/탭 템플릿, 공통 스탯 템플릿 및 커스텀 레이어를 `Config/LillyClothes/` 아래 XML로 백업·복원합니다.

기존 공통 제작·재료·스탯 설정은 업데이트 시 **기본 프리셋**으로 한 번 이관됩니다. 적용 버튼은 모든 Lilly-Clothes 의류 Def를 각자 지정된 프리셋으로 갱신하며, 프리셋을 적용하기 전에 원본 Def 스냅샷을 복원하므로 이전 프리셋의 값이 남지 않습니다.

모드 옵션의 **현재 모드 레시피 전체 등록** 버튼은 모든 의류·헤드웨어 제작법을 전용 재봉 작업대에서 사용할 수 있도록 활성화합니다. 각 건설된 Lilly-Clothes 재봉 작업대의 명령 버튼 **이 작업대 의상 레시피 재등록**은 해당 작업대의 Lilly-Clothes Bill을 먼저 전부 제거한 다음 현재 활성 레시피를 다시 생성합니다. 이 작업은 해당 작업대의 기존 Lilly-Clothes Bill에 개별 지정했던 재료 필터·품질·내구도·저장 위치·반복 정책을 초기화하며, 다른 모드 Bill과 다른 작업대는 변경하지 않습니다. 모드 옵션의 **장착품 개수 포함**을 켜면 새로 등록하는 Lilly-Clothes Bill의 TargetCount 계산에 폰이 착용·장비하거나 직접 소지한 제품도 포함합니다. 이 옵션은 신규 Bill 등록 시 기본값으로만 적용되며, 기존 Bill의 includeEquipped 값은 옵션 변경이나 세이브 로드로 덮어쓰지 않습니다. 새 작업 지시서의 기본 반복 정책은 `TargetCount`(기본값: 지도 내 완성품 10개까지), `RepeatCount`(지정한 제작 횟수), `Forever`(무한 반복) 중 선택할 수 있습니다. 레시피를 등록한 뒤 작업대에서 해당 의류의 새 Bill을 추가하면 선택한 반복 정책이 자동 적용됩니다. `TargetCount`는 해당 지도에 있는 완성품 수를 기준으로 목표에 도달하면 멈추고, 수량이 다시 줄면 제작을 재개합니다. 복사·붙여넣기한 Bill은 반복 정책을 자동 변경하지 않습니다. 일괄 등록 버튼은 로드된 모든 지도에서 현재 건설된 플레이어 소유 전용 재봉 작업대 각각에 누락된 Bill을 생성합니다. 기존 Bill은 중복 생성하지 않으며 다른 설정을 변경하지 않습니다. 15개 초과 시 바닐라 UI에서 숨겨지는 Add Bill 버튼도 Lilly-Clothes 전용 작업대에서는 계속 표시됩니다.

- **바닥 아이템 미관**: 공통 부모 `LillyClothes_EquipmentBase`에서 `Beauty=0`으로 지정합니다. 의상·헤드웨어를 바닥에 떨어뜨려도 해당 아이템이 방의 환경 미관을 낮추지 않습니다.

## 의상 색상 및 바닥 렌더링

의상·헤드웨어 PNG에는 완성된 색상과 명암이 포함됩니다. 제작에 Stuff를 사용하더라도 재료 색상이 의상에 덮어씌워지지 않도록 Stuff 색상 전달과 수동 색상 변경 컴포넌트를 별도로 처리합니다.

- **Stuff 색상 전달 차단**: 공통 `recipeMaker`의 `useIngredientsForColor=false`를 사용합니다. RimWorld 1.7에서는 이 값이 자동 생성 `RecipeDef`에 복사되어 재료 색상이 제작 결과에 전달되지 않습니다. Stuff 요구량, 허용 카테고리 및 Stuff 자체의 게임 밸런스 효과는 그대로 유지됩니다.
- **수동 색상 변경 옵션**: 모드 옵션의 **원본 의상 색상 유지 (CompColorable 제거)**가 기본적으로 켜져 있습니다. 켜져 있으면 Lilly-Clothes 의상·헤드웨어에서 `CompColorable`만 제거해 수동 색상 변경을 막습니다. 끄면 `CompColorable`을 유지해 아이템 색상을 수동 변경할 수 있습니다. 이 옵션은 Stuff 재료 색상 전달 차단과 독립적으로 동작합니다.
- **중립 그래픽 색상**: `ColorGenerator_Options`의 유일한 선택지는 흰색(RGBA 1,1,1,1)이며, 공통 `graphicData`는 흰색 색상과 `Graphic_Multi` / `Cutout` 셰이더를 사용합니다. 이는 완성된 PNG 색상이 그래픽 색상에 의해 추가로 변조되지 않도록 합니다.
- 옵션 변경은 새로 생성되는 아이템에 즉시 적용됩니다. 이미 생성된 아이템의 컴포넌트 구성은 저장한 게임을 다시 불러온 뒤 현재 설정에 맞춰집니다. 바닥 아이템과 폰 착용 상태에서 모두 색상을 확인합니다.

## Def 상속 구조 및 실제 헤어스타일

- `LillyClothes_EquipmentBase`: `ApparelMakeableBase`를 상속하는 공통 추상 Def입니다. 실제 `Defs/Apparel/Apparel_Base.xml`의 공통값은 Cloth 1개, `MaxHitPoints=10000`, `WorkToMake=1000`, `Mass=0.5`이며 자동 제작법은 `LillyClothes_TailoringBench`를 사용합니다. `useIngredientsForColor=false`로 재료 색상이 완성 텍스처에 덮이지 않도록 합니다.
- `LillyClothes_HeadwearBase`: 머리 전체를 덮는 `FullHead` 그룹과 바닐라 `Overhead` 착용 레이어를 사용합니다.
- `LillyClothes_ClothingBase`: 머리(`FullHead`)부터 목·몸통·어깨·팔·손·허리·다리·발까지 전체 인체 부위를 덮고 `LillyClothes_Layer_Outer`를 사용합니다. 일반 의상은 이 `bodyPartGroups`를 상속하며, 벨트·브로치 등 좁은 부위 장식품만 `Inherit="False"`로 전체 목록을 재정의합니다.
- 실제 착용형 아이템은 위 추상 Def 중 하나를 상속하고 `defName`, `label`, 아이콘 `graphicData.texPath`, 착용 `apparel.wornGraphicPath` 등 아이템 고유 경로를 지정합니다. 일반 의상은 부모의 `bodyPartGroups`를 상속하며, 벨트·브로치 등 장식품만 실제 덮는 부위에 맞춰 `Inherit="False"`로 재정의합니다. 공통 재료·내구도·작업량도 부모에서 상속하고 특별한 예외만 개별 재정의합니다.
- 실제 헤어스타일은 의류 `ThingDef`가 아니라 `HairDef`를 사용합니다. `Defs/Hair/Hair_Base.xml`의 `LillyClothes_HairBase`는 `HairDef`를 상속하는 별도 추상 베이스이며 기본 `styleGender`는 `Any`입니다. 구체 헤어 Def에서 `label`, `texPath`와 필요한 스타일 태그를 지정하고, 필요하면 `styleGender`를 개별 재정의합니다. 헤어스타일은 인벤토리 장비나 제작 대상이 아니므로 의상 베이스 및 재봉 작업대를 사용하지 않습니다.
- 헤어는 `Defs/Hair/<Group>/Hair_<Name>.xml`에 HairDef로 정의합니다. 방향별 텍스처는 `Textures/Hair/<Group>/<Name>/`, 번역은 `Languages/<언어>/DefInjected/HairDef/`에 둡니다. 헤어 길이는 가슴 길이가 기본이며, 머리카락만 찍힌 사진은 짧아도 제작합니다.

## 실제 헤어스타일 파일 및 텍스처 규칙

실제 헤어스타일은 의상과 별도 규칙을 사용합니다. 자세한 제작 절차는 [헤어스타일 아트 제작 스킬](.agents/skills/rimworld-hairstyle-art/SKILL.md)을 따릅니다.

- Def 파일: `Defs/Hair/<Group>/Hair_<Name>.xml`
- defName: `LillyClothes_Hair_<Name>`
- 텍스처 폴더: `Textures/Hair/<Group>/<Name>/`
- 기본 texPath: `Hair/<Group>/<Name>/<Name>` (`Textures/`, `.png`, 방향 접미사 제외)
- 방향 텍스처: `_north`, `_east`, `_south`를 기본으로 준비합니다. 서쪽이 동쪽과 비대칭이면 `_west`도 별도 제작합니다. 서쪽 파일이 없으면 게임이 동쪽을 반전해 사용할 수 있습니다.
- 기본 스타일 아이콘은 남쪽 텍스처를 사용합니다. 별도 아이콘이 필요할 때만 `<Name>_icon.png`와 `iconPath`를 추가합니다.
- 헤어와 의류 모두 네 방향 슬롯을 지원하지만, HairDef는 Apparel처럼 체형 접미사를 붙이지 않습니다.
- HairDef는 `Graphic_Multi`와 `CutoutHair` 셰이더를 사용하고 폰의 헤어 색상을 전달받으므로 중립적인 명암과 투명 배경을 기준으로 제작합니다.
- `styleGender`는 성별별 선택 가중치이지 하드 제한이 아닙니다. `styleTags`는 연령 필터 및 스타일 선택에 영향을 줄 수 있으므로 검증된 태그만 사용합니다.
- 헤어는 의상과 달리 `_Thin` 체형 접미사를 붙이지 않으며 HairDef 전용 규칙을 따릅니다. 헤어 텍스처의 기준 캔버스는 256×256px 정사각형입니다.

## 아이콘 및 파일명 규칙

모든 아이템은 인벤토리 아이콘과 착용 그래픽을 준비합니다. 일반 의상은 Thin 체형 파일(`_Thin_`)만 제작하며, 모자·헤드웨어는 체형 접미사 없는 방향별 그래픽만 제작합니다. 구체적인 경로와 예시는 [의상 아트 제작 스킬](.agents/skills/rimworld-apparel-art/SKILL.md)을 따릅니다.

## 게임 밸런스 및 이미지 규칙

- 목적은 외형 꾸미기이며 이동 속도, 방어력, 단열, 독성·진공 저항 등 성능 보너스를 추가하지 않습니다.
- 내구도와 아이템에 필수적인 값만 사용합니다. 불필요한 능력치 오버라이드를 만들지 않습니다.
- 각 의상 방향 PNG와 인벤토리 아이콘의 캔버스 크기는 정확히 256×256px입니다.
- 레이어 정의는 프로젝트 전용 고유 ID를 사용하고, 함께 착용할 의상 종류에 따라 실제 표시 순서를 검증합니다.

## 개발 문서

- [AI 작업 가이드](AI_WORK_GUIDE.md)
- [의상 아트 제작 스킬](.agents/skills/rimworld-apparel-art/SKILL.md)
- [헤어스타일 아트 제작 스킬](.agents/skills/rimworld-hairstyle-art/SKILL.md)
- [개발 계획](plan.md)
- [RimWorldModBase 공통 개발 지침](https://github.com/RimWorldLilly/RimWorldModBase/blob/master/README.MD)


## 이미지 제작 절차

불필요한 이미지 생성을 줄이기 위해 최초 샘플 이미지는 1장만 만든 뒤 곧바로 실제 게임용 의상 PNG를 제작합니다. 여러 후보·컨셉 보드·중간 렌더는 사용자가 요청한 경우에만 생성합니다. 자세한 규칙은 [의상 아트 제작 스킬](.agents/skills/rimworld-apparel-art/SKILL.md)을 따릅니다.


## 연구 및 제작 기술 제한

외형 꾸미기용 의상은 기본적으로 연구 선행 조건과 제작 기술 레벨 제한 없이 설계합니다. 사용자가 특정 의상에 제한을 명시적으로 요청한 경우에만 연구 선행 조건이나 제작 기술 요구사항을 추가합니다.


## 측면 의상 정렬

측면(east) 의상은 `docs/body-reference/Naked_Thin_east.png` 기준 사용자 결정값인 **12.1° 시계 방향**을 사용합니다. 의상의 어깨선·허리선·밑단·봉제선·주름과 장식 흐름도 몸체 자세에 맞춥니다.
## 전용 제작 작업대

- Def: `LillyClothes_TailoringBench` (`Defs/Buildings/Building_LillyClothes.xml`)
- 전기가 필요 없는 1×1 수동 재봉 작업대입니다.
- 모든 의상 및 헤드웨어의 자동 생성 제작법은 공통 `LillyClothes_EquipmentBase`에서 `recipeMaker.recipeUsers`를 전용 작업대로 지정해 연결합니다. 아이템마다 별도 `RecipeDef` XML을 만들 필요가 없습니다.
- 폰의 자동 재봉 작업 연결은 `Patches/WorkGivers/DoBillsMakeApparel.xml`에서 바닐라 `DoBillsMakeApparel`의 `fixedBillGiverDefs`에 전용 작업대를 추가해 처리합니다. 이 WorkGiver의 작업 유형은 `Tailoring`입니다. `recipeUsers`는 Bills에서 레시피를 허용하는 설정이고, `fixedBillGiverDefs`는 해당 작업자가 폰의 작업으로 처리할 작업대를 지정하는 별도 연결입니다.
- 그래픽 경로는 `Things/Building/Production/LillyClothes_TailoringBench`이며 해당 텍스처는 별도 제작이 필요합니다.


## 의류별 염색 허용

의류의 `CompColorable`을 유지할 항목을 Def 단위로 선택합니다.

- 기본값은 염색 비활성화이며, 선택한 의류만 `CompColorable`을 유지해 스타일링 스테이션에서 염색할 수 있습니다.
- 모드 옵션의 **의류별 염색 설정**은 의상 아이콘과 이름을 표시하는 바둑판 타일 그리드입니다. 이름 또는 DefName 검색, 타일 클릭을 통한 개별 허용·해제, 전체 허용·해제 기능을 지원합니다. 화면에 보이는 타일 행만 렌더링해 다수 의상에서도 스크롤 부담을 줄입니다.
- 이전 버전에서 전역 염색 제거 옵션을 끈 세이브는 기존 Lilly-Clothes 의류 전체를 허용 목록으로 자동 이관합니다. 이전 기본값(염색 비활성화)을 사용하던 세이브는 비활성 상태를 유지합니다.
- 설정은 Def의 컴포넌트 구성을 바꾸므로 새로 생성되는 의류 아이템부터 적용됩니다. 이미 존재하는 아이템 인스턴스의 컴포넌트는 소급 변경하지 않습니다.
- Lilly Framework의 프리셋별 기본 몸체 숨김 등 나머지 외형 설정은 유지됩니다. 기존 프리셋의 공통 `CompColorable` 제거 값은 사용하지 않으며, 이 의류별 허용 목록이 최종 적용됩니다.

## 폰 기본 몸체 숨기기

모드 옵션에서 **Lilly-Clothes 의상 착용 시 기본 몸체 숨기기**를 켜면 Lilly-Clothes에서 제공하는 일반 의상을 하나 이상 착용한 폰의 기본 몸체 그래픽만 숨깁니다.

- 기본값은 끄기이며, 기존 표시 동작을 유지합니다.
- **모든 모드의 의상에 적용** 옵션을 끄면 Lilly-Clothes 의상만 검사하고, 켜면 다른 모드의 일반 의상도 검사합니다.
- 모자(Overhead)와 안경(EyeCover) 등 머리 장식 레이어만 착용한 경우에는 두 설정 모두 몸체를 숨기지 않습니다.
- 머리, 헤어, 모자, 의상 및 다른 렌더 노드는 그대로 표시합니다.
- 조건에 해당하는 의상을 모두 벗으면 기본 몸체가 다시 표시됩니다.
- 폰 초상화에도 동일한 설정이 적용됩니다.


## 랜덤 의상 애드온

랜덤 의상 Def, 스탯, 전용 레이어, 저장고 카테고리, 재봉 작업대, 제작 레시피, 외형 선택과 텍스처 풀은 독립 모드 [Lilly Random Apparel](https://github.com/RimWorldLilly/Lilly-Random-Apparel)가 전적으로 소유합니다. Lilly-Clothes는 이 기능들의 필수 의존성이 아니며 자기 의상과 제작 설정만 관리합니다. 기존 DefName과 아이템별 외형 저장 키는 세이브 호환을 위해 유지됩니다.

랜덤 텍스처 풀 조회, 선택됨/선택 안 됨 필터, 일괄 추가·제외 및 적용/취소 기능은 Lilly Random Apparel 자체 설정창에서만 제공합니다. Lilly-Clothes의 의류 프리셋 창에는 랜덤 의상 텍스처 탭이나 별도 편집 진입점을 제공하지 않습니다.

Lilly Random Apparel을 사용하지 않는 경우 이 모드는 일반 의류·헤드웨어와 의류 프리셋 기능만 제공합니다.

## 전체 작업대 레시피 제거

- **모든 작업대에서 Lilly-Clothes 레시피 제거**는 로드된 모든 지도에서 플레이어 소유 작업대를 확인하고 Lilly-Clothes 의상을 생산하는 Bill만 제거합니다.
- 해당 Lilly-Clothes 의상 레시피는 세이브 설정에도 비활성화 상태로 저장되므로 저장 후 다시 불러와도 되살아나지 않습니다. 다시 사용하려면 **모든 레시피 등록**을 실행합니다.
- 다른 모드의 작업 지시서는 제거하지 않습니다.

## 염색 허용 타일

- 의류별 염색 허용 창은 체크박스 대신 의상 아이콘 타일 전체를 클릭해 허용·해제합니다. 선택된 타일은 선택 강조로 표시합니다.
