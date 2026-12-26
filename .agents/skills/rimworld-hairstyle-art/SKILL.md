---
name: rimworld-hairstyle-art
description: Read when creating, editing, organizing, or validating actual RimWorld 1.7 pawn hairstyles based on HairDef, including directional textures, hair tinting, style tags, file naming, and styling UI checks.
---

# RimWorld 실제 헤어스타일 제작 스킬

## 적용 범위

이 스킬은 Lilly-Clothes에서 폰의 실제 헤어스타일을 추가·수정할 때 사용한다. 모자, 리본, 티아라, 헤드드레스, 후드처럼 폰이 장비로 착용하는 머리 장식품에는 적용하지 않는다. 착용형 머리 장식품은 기존 의상 아트 제작 스킬과 `LillyClothes_HeadwearBase` 규칙을 따른다.

헤어스타일은 `ThingDef`/`Apparel`이 아니라 RimWorld 1.7의 `HairDef`다. 의류의 재료, 내구도, 제작 작업대, `ApparelLayerDef`, `wornGraphicPath`, 체형 접미사 및 의상 PNG 크기 제한을 헤어스타일에 그대로 적용하지 않는다.

## 1. RimWorld 1.7 구현 근거

작업 전 다음 실제 게임 소스를 확인한다.

- [HairDef.cs](https://github.com/RimWorldLilly/RimWorldLib/blob/main/Assembly-CSharp/RimWorld/HairDef.cs)
- [StyleItemDef.cs](https://github.com/RimWorldLilly/RimWorldLib/blob/main/Assembly-CSharp/RimWorld/StyleItemDef.cs)
- [Graphic_Multi.cs](https://github.com/RimWorldLilly/RimWorldLib/blob/main/Assembly-CSharp/Verse/Graphic_Multi.cs)
- [PawnRenderNode_Hair.cs](https://github.com/RimWorldLilly/RimWorldLib/blob/main/Assembly-CSharp/Verse/PawnRenderNode_Hair.cs)
- [PawnStyleItemChooser.cs](https://github.com/RimWorldLilly/RimWorldLib/blob/main/Assembly-CSharp/RimWorld/PawnStyleItemChooser.cs)
- [ApparelGraphicRecordGetter.cs](https://github.com/RimWorldLilly/RimWorldLib/blob/main/Assembly-CSharp/RimWorld/ApparelGraphicRecordGetter.cs)

확인된 RimWorld 1.7 동작:

1. `HairDef`는 `StyleItemDef`를 상속한다.
2. `HairDef.GraphicFor`는 `texPath`로 `Graphic_Multi`를 만들고 기본 셰이더 `ShaderDatabase.CutoutHair` 및 폰의 현재 헤어 색상을 전달한다.
3. `Graphic_Multi`는 `_north`, `_east`, `_south`, `_west` 네 방향 슬롯을 읽는다.
4. `StyleItemDef.Icon`은 `iconPath`가 지정되어 있으면 그 경로를 읽고, 비어 있으면 `texPath + "_south"`를 아이콘 텍스처로 읽는다.
5. `PawnRenderNode_Hair`는 헤어 Def가 없거나 `noGraphic=true`인 경우 헤어를 그리지 않는다. Baby/Newborn 발달 단계도 기본 헤어 렌더링 대상이 아니다.
6. 바닐라 `ApparelGraphicRecordGetter`도 `Graphic_Multi`를 사용하므로 의류와 헤어 모두 네 방향을 표현할 수 있다. 방향 슬롯 수가 다른 것은 아니다.
7. 일반 의류는 `Overhead`/`EyeCover`가 아닌 경우 `wornGraphicPath + "_" + bodyType.defName` 경로를 사용하지만, `HairDef`는 `texPath`를 직접 사용한다. 헤어에는 `_Female` 등의 Apparel 체형 접미사를 붙이지 않는다.

게임 소스와 실제 사용 중인 RimWorld 1.7 참조 DLL의 차이가 있으면 참조 DLL과 게임 데이터에서 재검증한다. 다른 버전이나 모드의 커스텀 Graphic 동작을 바닐라 규칙으로 간주하지 않는다.

## 2. 공통 HairDef 상속 구조

공통 베이스 경로:

    Defs/Hair/Hair_Base.xml

공통 부모 Def 이름:

    LillyClothes_HairBase

구체 헤어스타일은 다음처럼 상속한다.

    <HairDef ParentName="LillyClothes_HairBase">
      <defName>LillyClothes_Hair_ShortBob</defName>
      <label>short bob</label>
      <texPath>Hair/General/ShortBob/ShortBob</texPath>
    </HairDef>

이 코드는 구조 예시다. 실제 이름, 성별 취향, 스타일 태그 및 텍스처 경로는 디자인을 확인한 뒤 지정한다.

공통 베이스에는 개별 디자인에 종속되는 `label`, `texPath`, `iconPath`, `styleTags`, `requiredGene`, `requiredMutant`를 임의로 넣지 않는다. 공통 `styleGender` 기본값은 `Any`로 유지한다. 구체 헤어스타일에서 명확한 디자인 요구가 있는 경우에만 개별 Def에서 재정의한다.

헤어스타일에 의류 계층의 다음 요소를 추가하지 않는다.

- `ThingDef`, `Apparel`, `ApparelMakeableBase`
- `LillyClothes_EquipmentBase`, `LillyClothes_HeadwearBase`, `LillyClothes_ClothingBase`
- `apparel.layers`, `bodyPartGroups`, `wornGraphicPath`
- `recipeMaker`, `RecipeDef`, 제작 재료·내구도·작업량
- `ApparelLayerDef` 및 `Overhead` 착용 레이어

## 3. Def 파일 및 식별자 규칙

표준 구조:

    Defs/
      Hair/
        Hair_Base.xml
        General/
          Hair_ShortBob.xml
          Hair_LongWaves.xml

규칙:

- 공통 추상 Def는 `Defs/Hair/Hair_Base.xml`에 둔다.
- 구체 Def 파일은 `Defs/Hair/<Group>/Hair_<Name>.xml` 패턴을 사용한다.
- `defName`은 `LillyClothes_Hair_<Name>` 형식으로 고유하게 지정한다.
- `<Name>`은 영문 ASCII PascalCase를 사용한다. 공백, 한글, 방향 접미사는 넣지 않는다.
- 파일명, `defName`, 텍스처 stem의 `<Name>` 부분을 동일하게 유지한다.
- 하나의 헤어스타일은 하나의 독립된 텍스처 폴더를 사용한다.
- 실제 헤어스타일은 장비 Def가 아니므로 `Apparel_` 파일명이나 의상 카테고리를 사용하지 않는다.

## 4. 텍스처 경로와 파일명 규칙

표준 구조:

    Textures/
      Hair/
        General/
          ShortBob/
            ShortBob_north.png
            ShortBob_east.png
            ShortBob_south.png
            ShortBob_west.png     (서쪽이 동쪽의 단순 반전과 다를 때)
            ShortBob_icon.png     (별도 아이콘이 필요할 때만)

기본 `texPath`:

    Hair/General/ShortBob/ShortBob

규칙:

- `texPath`는 `Textures/` 폴더를 기준으로 한 상대 경로다.
- `texPath`에 `Textures/` 접두사, `.png` 확장자, 방향 접미사를 넣지 않는다.
- `texPath`는 방향별 파일이 공유하는 stem까지 지정한다.
- 텍스처는 PNG로 관리하고 경로·파일명의 대소문자를 XML과 정확히 일치시킨다.
- 일반 의류의 `_Female`, `_Male`, `_Fat`, `_Hulk` 체형 접미사를 사용하지 않는다. HairDef에는 Apparel의 체형 경로 생성 로직이 적용되지 않는다.
- 서로 다른 Def가 같은 `texPath`를 실수로 공유하지 않도록 한다.

## 5. 방향별 그래픽 규칙

헤어와 의류는 모두 `Graphic_Multi`의 네 방향 슬롯을 사용한다.

| 방향 | 접미사 |
|---|---|
| 북쪽 | `_north` |
| 동쪽 | `_east` |
| 남쪽 | `_south` |
| 서쪽 | `_west` |

**기본 권장 구성은 북쪽·동쪽·남쪽 3장이다.** 서쪽 이미지가 없으면 `Graphic_Multi`가 동쪽 이미지를 서쪽에 재사용하고, 기본 HairDef 경로에서는 해당 이미지를 좌우 반전한다. 이 방식은 동쪽과 서쪽 디자인이 거울상으로 대응할 때 적합하며 현재 의상 자산의 3방향 제작 방식과 같은 개념이다.

서쪽에 별도의 가르마, 리본, 핀, 묶은 머리 위치 또는 비대칭 실루엣이 있다면 `_west.png`를 추가해 반전 대체를 사용하지 않는다. 북쪽·남쪽도 뒤통수와 앞머리 실루엣이 달라지는 만큼 별도 제작을 기본으로 한다.

기술적으로 `Graphic_Multi`는 일부 방향 파일이 빠져도 다른 방향으로 대체한다. 북쪽이 없으면 남쪽을 우선 사용하고, 남쪽이 없으면 북쪽 이미지를 사용한다. 동쪽 또는 서쪽이 없으면 반대편 이미지를 사용할 수 있다. 그러나 이 fallback은 외형의 비대칭을 보존하지 않으므로 필수 자산을 생략하는 편법으로 사용하지 않는다.

기본 스타일 아이콘도 `texPath + "_south"`를 사용하므로 별도 `iconPath`가 없다면 `_south.png`를 반드시 둔다. 네 방향을 모두 제작하는 경우에도 캔버스 크기와 기준 원점은 동일하게 유지한다.

## 6. 아이콘 규칙

헤어스타일은 Apparel 아이템처럼 인벤토리 아이콘이 필수인 장비가 아니다. 스타일 선택 UI는 `StyleItemDef.Icon`을 사용한다.

- `iconPath`를 지정하지 않으면 `texPath + "_south"`가 아이콘이 된다.
- 별도 아이콘이 필요할 때만 `<Name>_icon.png`를 만들고 `iconPath`에 확장자를 제외한 경로를 지정한다. 예: `Hair/General/ShortBob/ShortBob_icon`.
- 전용 아이콘을 지정해도 방향별 헤어 그래픽의 `texPath`는 변경하지 않는다.
- 일반적인 가시 헤어스타일에는 `noGraphic=true`를 설정하지 않는다. 이 값은 렌더링을 끄고 기본 아이콘 대신 ClearTex를 사용한다.

## 7. 색상, 셰이더 및 픽셀 아트

- 기본 그래픽은 `CutoutHair` 셰이더를 사용하고 폰의 현재 헤어 색상을 전달받는다.
- 특별한 호환 요구가 없다면 `overrideShaderTypeDef`를 지정하지 않는다.
- 헤어 PNG는 게임의 HairColor 틴트를 고려해 무채색 또는 중립적인 명암으로 제작한다. 강한 고유 색을 텍스처에 미리 입히면 게임 색상과 함께 적용되어 예상과 달라질 수 있다.
- 색상이 중요한 디자인은 실제 인게임 헤어 색상 선택값을 적용해 검사한다.
- 투명 배경과 정상적인 알파를 사용한다. 배경, 머리·얼굴·몸체 텍스처를 헤어 PNG에 구워 넣지 않는다.
- 헤어 2배 해상도 제작 (2026-12-26 사용자 최종 승인 상태): 방향 파일은 머리 표시 크기의 2배 해상도로 만든다(256×256px 정사각, 긴 헤어도 정사각 안에 맞춤. 세로 긴 캔버스는 정사각 메시에서 눌리므로 금지). Def에는 그래픽 스케일을 적용하지 않는다. 게임 내 확인 결과 스케일 없이도 표시 크기가 맞으므로 HairDef에 drawSize나 스케일용 modExtensions를 넣지 않는다(이전 drawSize (0.5, 0.5) 규칙은 폐기). 배치 좌표(bbox)는 기존 128 기준의 정확히 2배를 유지한다.
- 2배 해상도는 기존 파일을 단순 확대해서 만들면 안 된다. 고해상도로 새로 그린 뒤 256 캔버스로 축소한다. 외곽선 계단 현상이 보이면 실패다. 알파 가장자리는 안티앨리어싱으로 부드럽게 하되 면이 뭉개지면 안 된다. (이전 '알파 이진, nearest만' 규칙은 폐기.)
- 헤어 외곽선 (2026-12-26 개정): 바깥 실루엣은 머리 외곽선 두께에 맞춘 굵은 검정선, 안쪽 선은 검정이 아니라 어두운 스와치 색으로 옅고 얇게 그린다. 내부선을 전부 검정으로 그려 철망처럼 만들지 않는다.
- 헤어 색 (2026-12-26 개정, Roo 가이드 참조): 회색조 3단계 스와치(밝음·중간·어두움), 중간톤 면+부드러운 그라데이션 명암. 하이라이트는 위쪽, 그림자는 아래쪽. 딱딱한 경계 명암·강한 고유 색 사전 채색 금지. 기존 흰색 메인+5% 회색 규칙은 폐기한다.
- 헤어 그림체는 림월드 그림체에 맞춘다: 단순한 덩어리 면 + 굵은 외곽선. 세밀한 가닥·강한 명암·얇은 선 금지.
- 픽셀 경계와 픽셀 밀도는 RimWorld Core의 기본 헤어 텍스처와 비교하되, 외곽선 두께는 위 256 파일 기준 약 3px 규칙을 우선한다.
- 의상 해상도 규칙을 헤어에 적용하지 않는다. 헤어 캔버스는 256×256 정사각이다.
- 방향별 PNG는 동일한 캔버스 크기와 원점을 유지한다. 중앙 정렬이나 크롭으로 실제 머리 위치가 바뀌지 않도록 한다.
- 헤어 캔버스 게임 표시 기본값은 128×128px이고 실제 파일은 2배인 256×256px이다. 긴 헤어도 정사각 캔버스 안에 맞춘다. 세로 긴 캔버스는 정사각 메시에서 눌려 좌표가 어긋나므로 쓰지 않는다 (2026-12-26 확인). 알파가 캔버스 경계에 닿으면 잘린 것으로 보고 다시 만든다 (2026-12-25 사용자 지시).
- 개별 점검 프리뷰는 `docs/previews/hair/<Item>.png`에 576×576(위 행 체형 뒤+헤어 앞, 아래 행 헤어 뒤+체형 앞 반투명 25%)으로 둔다. 머리 배치는 Thin headOffset (0.09, 0.34) 공식 기준 몸통 위 29px·east 오른쪽 8px(128 기준), 배율 1.0.

## 8. 성별, 스타일 태그 및 조건부 표시

### `styleGender`

RimWorld 1.7의 `StyleGender` 값은 `Any`, `Female`, `FemaleUsually`, `MaleUsually`, `Male`이다.

`styleGender`는 성별에 따른 선택 가중치에 관여하며, 특정 성별에게만 표시되는 하드 제한이 아니다. 이데올로기 스타일 설정과 Pawn의 다른 조건도 결과에 영향을 준다. 공통 기본값은 `Any`로 하고, 디자인상 성별 취향을 줄 이유가 있을 때만 개별 Def에서 변경한다.

### `styleTags`

- `styleTags`는 단순한 장식용 분류가 아니다. PawnStyleItemChooser의 연령 단계별 `hairStyleFilter`, 종족·문화·이데올로기 스타일 선택 가중치에 사용될 수 있다.
- RimWorld 1.7 게임 데이터와 소스에서 확인된 태그만 사용한다. 임의 태그는 연령 필터나 자동 헤어 선택에서 기대한 동작을 하지 않을 수 있다.
- 모든 헤어에 `HairShort` 등의 태그를 무조건 복사하지 않는다. 실제 실루엣과 연령 필터 목적에 맞는 경우에만 넣는다.
- 영향이 불확실하면 태그를 비워 두고 게임 내 자동 선택 결과를 확인한다.

### `requiredGene` / `requiredMutant`

- 이 필드는 헤어스타일 사용 허용 여부의 조건에 영향을 줄 수 있다.
- 특정 유전자 또는 돌연변이 전용 헤어가 명확한 경우에만 사용한다.
- 일반 헤어에 불필요한 DLC 전용 조건을 추가하지 않는다.
- Biotech/Anomaly 관련 Def가 필요하면 실제 RimWorld 1.7 Def와 조건부 로딩 규칙을 확인한다.

## 9. 번역 및 XML 작성

- 각 구체 HairDef는 고유한 `defName`과 번역 가능한 `label`을 가져야 한다.
- 한국어·영어 표시 이름을 제공할 때는 `Languages/Korean/DefInjected/HairDef/` 및 `Languages/English/DefInjected/HairDef/`의 Def 이름 기반 XML을 사용한다. 현재 저장소의 언어 폴더 및 DefInjected 구조를 먼저 확인하고 프로젝트에서 이미 사용하는 파일 분할 규칙을 따른다.
- `defName`, `texPath`, `styleTags` 등 식별자와 경로에는 번역 문구를 넣지 않는다.
- 확인되지 않은 필드, Def 이름, 스타일 태그 또는 부모 Def를 추측해 작성하지 않는다.
- Def를 추가하면 Def XML, 텍스처 파일, `texPath`, 선택적 `iconPath`, 한국어·영어 번역을 같은 작업에서 대조한다.

## 10. 이미지 제작 진행 원칙

- 디자인 참고 자료와 Core의 실제 헤어 텍스처를 열어 머리선, 정수리, 귀 주변, 뒤통수, 목 뒤 길이, 픽셀 밀도 및 투명 경계를 확인한다.
- 사용자가 제공한 디자인을 우선하며, 사용자가 정하지 않은 헤어 종류나 수량을 임의로 확정하지 않는다.
- 불필요한 이미지 생성을 피한다. 최초 샘플이 필요한 경우 1장만 만든 뒤 확인하고 실제 게임용 방향 PNG 제작으로 진행한다. 반복적인 후보·컨셉 보드·중간 렌더를 만들지 않는다.
- 최종 자산은 투명 배경 PNG다. 시안 및 합성 검사용 이미지는 `docs/` 아래에 두고 `Textures/`에 넣지 않는다.
- 기준 머리 이미지와 합성해 앞머리·귀·목 뒤·뒤통수의 정렬을 직접 수정한다.
- Def, 텍스처, 번역을 함께 추가한다. 텍스처만 올리고 Def나 번역을 빠뜨리지 않는다.

## 11. 검증 체크리스트

### Def와 파일

- [ ] 구체 Def가 `HairDef`이고 `LillyClothes_HairBase`를 상속한다.
- [ ] `defName`이 `LillyClothes_Hair_<Name>` 규칙을 따른다.
- [ ] `texPath`는 `Textures/` 기준 상대 경로이며 확장자 및 방향 접미사가 없다.
- [ ] `_north`, `_east`, `_south` PNG가 있고, 서쪽 디자인이 비대칭이면 `_west` PNG도 있다.
- [ ] `iconPath`가 있으면 해당 PNG가 존재한다. 없으면 `texPath + "_south"` PNG가 존재한다.
- [ ] Def 파일명, `defName`, 텍스처 stem의 이름이 일관된다.
- [ ] 한국어·영어 `label` 번역이 있다.

### 이미지

- [ ] 방향별 캔버스 크기와 기준 원점이 동일하다.
- [ ] 네 방향을 모두 별도 PNG로 만들었거나, 서쪽을 동쪽의 좌우 반전으로 대체해도 자연스러운 디자인임을 확인했다.
- [ ] 투명 배경과 알파 경계에 잔여 배경색이 없다.
- [ ] 헤어 파일이 256×256 정사각이고 Def에 drawSize·스케일용 modExtensions가 없으며, 단순 확대가 아니라 고해상도로 다시 그려 축소해 외곽선 계단 현상이 없다. 회색조 3단계 스와치+그라데이션, 바깥 굵은 검정 외곽선+안쪽 옅은 선이다.
- [ ] 기본 HairColor 틴트를 적용했을 때 색상과 명암이 의도와 맞는다.
- [ ] Core 헤어 텍스처와 픽셀 밀도 및 인게임 머리 크기를 비교했다.

### 게임

- [ ] RimWorld 1.7에서 Def 로드 오류가 없다.
- [ ] Styling Station의 Hair 탭에서 기본 south 아이콘 또는 별도 아이콘이 표시된다.
- [ ] Pawn HairColor에 따라 헤어가 정상적으로 틴트된다.
- [ ] 폰을 북·동·남·서로 회전해 모든 방향 슬롯과 반전 결과를 확인했다.
- [ ] `styleGender`를 변경했다면 다른 성별의 테스트 폰에서 선택 가중치를 확인했다.
- [ ] `styleTags`를 설정했다면 연령 필터와 자동 스타일 선택을 확인했다.
- [ ] `requiredGene`/`requiredMutant`를 사용했다면 조건에 맞는 폰과 맞지 않는 폰을 각각 확인했다.
- [ ] Baby/Newborn에서 헤어가 렌더링되지 않는 기본 동작을 Def 오류로 오판하지 않았다.
- [ ] 텍스처 누락, Def 경로, XML 및 로그 오류가 없다.

XML 파싱, 파일 경로 확인, Styling Station, HairColor, 방향별 렌더링은 서로 다른 검증 단계다. 실행하지 않은 검사는 완료로 표시하지 않는다.

## 12. 작업 보고

헤어스타일을 추가하거나 수정하면 다음을 기록한다.

- 표시 이름과 `defName`
- `texPath`와 텍스처 폴더
- 실제 방향 PNG 구성(북·동·남 및 선택적인 서쪽)
- 별도 아이콘 사용 여부 및 `iconPath`
- 각 PNG의 실제 픽셀 크기
- `styleGender`, `styleTags`, `requiredGene`, `requiredMutant` 설정 근거
- XML·경로·번역·Styling Station·HairColor·네 방향 게임 렌더링 검증 결과
- 실행하지 못한 테스트와 알려진 제한


## 13. 제작·검증 추가 규칙 (2026-12-26, Roo 헤어 가이드 + 헤어 텍스처 스킬 참조)

- 방향: south/north/east 기본, west는 Graphic_Multi가 east를 반전 재사용하므로 비대칭일 때만 별도 제작한다. north는 뒤통수 전체를 덮는 뒷면으로 따로 그린다.
- 기준 머리: average 머리형에 맞추고 narrow는 게임 자동 축소에 맡긴다. 원본 사진은 머리 템플릿 위에 반투명으로 얹어 맞춘다. 정렬은 bbox 중심이 아니라 머리 돔/얼굴 중심 기준, 정수리·헤어라인이 방향 전환 시 튀지 않게 한다.
- 길이: 가슴까지 내려오는 것만. 머리카락만 찍힌 사진은 짧아도 만든다.
- 색·선: 회색조 3단계 스와치, 중간톤 면, 부드러운 그라데이션 명암(하이라이트 위·그림자 아래), 바깥 굵은 검정 외곽선+안쪽 옅은 선. 자세한 내용은 7절.
- 투명도: RGBA, 배경 알파 0, 템플릿 잔여물 금지, 반투명은 가장자리 안티앨리어싱 범위만. 어두운·밝은 배경 양쪽에서 확인한다.
- 파일명: 공백·특수문자 금지(_·-만), 방향 소문자, PNG. texPath에 확장자·방향 접미사 금지. south는 아이콘으로도 쓰이므로 정상 텍스처여야 한다.
- 검증: 방향 전환, 여러 머리색(어두운색·중간 갈색·금발·채도 높은 색), 다른 머리 형태를 가능하면 게임에서 확인한다. 못 했으면 '게임 내 검증 미실시'로 명시한다.
- 참고: Steam 가이드 [1.3 & 1.4] Creating a Hair Mod for RimWorld (Roo), RimWorld 1.7 헤어 텍스처 제작 스킬. 1.7 코드와 충돌하면 1.7을 우선한다.
