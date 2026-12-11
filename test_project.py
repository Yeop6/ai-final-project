import pytest

import config
from main import 읽기, 정제


# 테스트 케이스: 슬라이드 12 캡처 이미지 삽입 위치
# 캡처 기준: 정상 행, 예외 행, 최댓값 경계, 파일 예외, 분류 정규화
def _행(설정, 값, 분류="테스트 과목"):
	return {
		설정["날짜열"]: "2026-01-01",
		설정["분류열"]: 분류,
		설정["수치열"]: 값,
	}


def test_정상_행은_정제되어_남는다():
	설정 = config.설정()
	남김, 버림 = 정제([_행(설정, "13")], 설정)

	assert 남김 == [("2026-01-01", "테스트과목", 13)]
	assert sum(버림.values()) == 0


@pytest.mark.parametrize(
	"값, 버림사유",
	[
		("", "수치가 비어 있음"),
		("문자", "숫자가 아님"),
		("-1", "범위 밖"),
		("601", "범위 밖"),
	],
)
def test_예외_유효하지_않은_수치는_버린다(값, 버림사유):
	설정 = config.설정()
	남김, 버림 = 정제([_행(설정, 값)], 설정)

	assert 남김 == []
	assert 버림[버림사유] == 1


@pytest.mark.parametrize("값", ["0", "1", "599", "600"])
def test_경계값_최댓값까지_유효하다(값):
	설정 = config.설정()
	남김, 버림 = 정제([_행(설정, 값)], 설정)

	assert len(남김) == 1
	assert 남김[0][2] == int(값)
	assert 버림["범위 밖"] == 0


def test_없는_파일은_파일없음_예외가_발생한다(tmp_path):
	with pytest.raises(FileNotFoundError):
		읽기(tmp_path / "없는.csv")


@pytest.mark.parametrize(
	"분류, 정규화결과",
	[("테 스 트 과 목", "테스트과목"), (" English ", "영어")],
)
def test_분류의_공백과_영문별칭을_정규화한다(분류, 정규화결과):
	설정 = config.설정()
	남김, _ = 정제([_행(설정, "13", 분류)], 설정)

	assert 남김[0][1] == 정규화결과
