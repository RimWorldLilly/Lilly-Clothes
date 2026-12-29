[AI 작업 가이드](AI_WORK_GUIDE.md) | [의상 아트 제작 스킬](.agents/skills/rimworld-apparel-art/SKILL.md) | [헤어스타일 아트 제작 스킬](.agents/skills/rimworld-hairstyle-art/SKILL.md) | [공통 개발 지침](https://github.com/RimWorldLilly/RimWorldModBase/blob/master/README.MD)

[한국어](README.ko.md) | [English](README.en.md)

# Lilly-Clothes

RimWorld 1.7용 현대 여성 의상 및 외형 꾸미기 모드입니다.

게임 성능을 높이는 장비가 아니라 폰의 외형을 꾸미는 것이 목적입니다. 일반 의상은 Thin 체형만 지원하며, 다른 체형에서의 렌더링 형태는 확인 전까지 추정하지 않습니다. 의상 방향 PNG와 인벤토리 아이콘은 각각 정확히 256×256px입니다. 착용형 의류는 공통·헤드웨어·일반 의상용 추상 ThingDef 계층을 사용하고, 실제 헤어스타일은 별도의 HairDef 계층을 사용합니다. 일반 의상은 프로젝트 전용 착용 레이어를 사용합니다. Stuff 재료의 색상이 결과물에 전달되지 않도록 설정하며, 수동 색상 변경 컴포넌트 제거 옵션은 기본 활성화입니다. 흰색 그래픽 색상과 Cutout 설정으로 원본 텍스처 색조를 유지하고, Beauty는 0으로 설정해 바닥에 놓여도 방의 미관에 페널티를 주지 않습니다. 내구도와 아이템에 필수적인 값 외에는 전투·이동·환경 성능 보너스를 부여하지 않습니다. 모든 의류·헤드웨어는 공통 부모에서 기본 저장고 분류인 `의류 > Lilly-Clothes`를 상속합니다.


의상 제작은 기본적으로 연구 선행 조건과 제작 기술 레벨 제한을 두지 않습니다. 사용자가 명시적으로 요청한 경우에만 개별 의상에 제한을 추가합니다.


Lilly-Clothes 공통 의상 설정 UI와 프리셋은 필수 의존성 [Lilly Framework](https://github.com/RimWorldLilly/Lilly-Framework)를 사용합니다. 기존 Lilly-Clothes 설정·프리셋·대상 할당은 첫 실행 시 Framework 프리셋 라이브러리로 자동 이관됩니다.

전용 수동 재봉 작업대 Def `LillyClothes_TailoringBench`가 추가되었습니다. 모든 의상과 헤드웨어는 공통 `LillyClothes_EquipmentBase`의 자동 제작법을 상속하며, `recipeMaker.recipeUsers`로 Bills 목록에 표시됩니다. 또한 `Patches/WorkGivers/DoBillsMakeApparel.xml`에서 바닐라 `DoBillsMakeApparel`의 `fixedBillGiverDefs`에 전용 작업대를 등록해 `Tailoring` 작업 유형이 활성화된 폰이 자동으로 재봉 작업을 수행할 수 있도록 합니다. 모드 옵션에서 Lilly-Clothes 또는 모든 모드의 일반 의상을 착용한 폰의 기본 몸체 렌더링을 숨길 수 있습니다. 전체 레시피 일괄 등록은 제작법을 활성화하고, 로드된 모든 지도에서 건설된 플레이어 소유 전용 재봉 작업대 각각에 누락된 Bill을 추가합니다. 신규 Bill에는 모드 옵션의 TargetCount / RepeatCount / Forever 정책과 수량을 적용하며, 기존 Bill은 변경하지 않습니다. Bill이 15개를 넘은 후에도 Lilly-Clothes 전용 작업대에서는 Add Bill 버튼이 표시됩니다.
