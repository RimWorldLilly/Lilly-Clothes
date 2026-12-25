[AI 작업 가이드](AI_WORK_GUIDE.md) | [의상 아트 제작 스킬](.agents/skills/rimworld-apparel-art/SKILL.md) | [헤어스타일 아트 제작 스킬](.agents/skills/rimworld-hairstyle-art/SKILL.md) | [공통 개발 지침](https://github.com/RimWorldLilly/RimWorldModBase/blob/master/README.MD)

[한국어](README.ko.md) | [English](README.en.md)

# Lilly-Clothes

RimWorld 1.7용 현대 여성 의상 및 외형 꾸미기 모드입니다.

게임 성능을 높이는 장비가 아니라 폰의 외형을 꾸미는 것이 목적입니다. 착용형 의류는 공통·헤드웨어·일반 의상용 추상 ThingDef 계층을 사용하고, 실제 헤어스타일은 별도의 HairDef 계층을 사용합니다. 일반 의상은 프로젝트 전용 착용 레이어를 사용합니다. 의상 PNG의 가로·세로 크기는 각각 최대 192px입니다. 의상·헤드웨어는 Stuff 재료를 사용해도 재료 색상이 결과물에 전달되지 않도록 설정하며, 수동 색상 변경 컴포넌트 제거 옵션은 기본 활성화입니다. 흰색 그래픽 색상과 Cutout 설정으로 원본 텍스처 색조를 유지하고, Beauty는 0으로 설정해 바닥에 놓여도 방의 미관에 페널티를 주지 않습니다. 내구도와 아이템에 필수적인 값 외에는 전투·이동·환경 성능 보너스를 부여하지 않습니다.


의상 제작은 기본적으로 연구 선행 조건과 제작 기술 레벨 제한을 두지 않습니다. 사용자가 명시적으로 요청한 경우에만 개별 의상에 제한을 추가합니다.


전용 수동 재봉 작업대 Def `LillyClothes_TailoringBench`가 추가되었습니다. 모든 의상과 헤드웨어는 공통 `LillyClothes_EquipmentBase`의 자동 제작법을 상속하며, `recipeMaker.recipeUsers`로 Bills 목록에 표시됩니다. 또한 `Patches/WorkGivers/DoBillsMakeApparel.xml`에서 바닐라 `DoBillsMakeApparel`의 `fixedBillGiverDefs`에 전용 작업대를 등록해 `Tailoring` 작업 유형이 활성화된 폰이 자동으로 재봉 작업을 수행할 수 있도록 합니다. 모드 옵션에서 Lilly-Clothes 또는 모든 모드의 일반 의상을 착용한 폰의 기본 몸체 렌더링을 숨길 수 있습니다.
