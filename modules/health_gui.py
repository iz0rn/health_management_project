"""건강정보를 화면에서 관리하는 프로그램입니다."""

# AI 사용 기록
# - AI: Copilot SDK
# - 목적: 처음 배우는 학생도 이해하기 쉬운 건강관리 GUI 작성
# - 프롬프트: "health_gut.py 대학생 1학년이 만든 수준으로 다시 만들어줘"
# - 사용자: 김민재
# - 사용일: 2026-11-30

import tkinter as tk
from tkinter import messagebox, simpledialog, ttk

from modules.health_db import HealthRecord, HealthRecordManager, StorageError
from modules.health_logic import HealthManager


class HealthGUI:
    """건강정보 창과 버튼 기능을 관리합니다."""

    def __init__(self, root):
        self.root = root
        self.root.title("건강정보 관리")
        self.root.geometry("900x550")

        self.db = HealthRecordManager()
        self.manager = HealthManager()

        self._make_window()
        self._load_starting_data()
        self._show_records(self.manager.get_all())

    def _make_window(self):
        """버튼과 건강정보 표를 만듭니다."""
        button_frame = ttk.Frame(self.root, padding=10)
        button_frame.pack(fill="x")

        buttons = [
            ("추가", self._add_record),
            ("수정", self._update_record),
            ("삭제", self._delete_record),
            ("검색", self._search_records),
            ("전체 보기", self._show_all_records),
            ("평균", self._show_average),
        ]
        for text, action in buttons:
            ttk.Button(button_frame, text=text, command=action).pack(
                side="left", padx=3
            )

        ttk.Label(button_frame, text="파일 형식:").pack(side="left", padx=(15, 3))
        self.format_box = ttk.Combobox(
            button_frame,
            values=self.db.FORMATS,
            state="readonly",
            width=8,
        )
        self.format_box.set("json")
        self.format_box.pack(side="left", padx=3)

        ttk.Button(button_frame, text="저장", command=self._save_records).pack(
            side="left", padx=3
        )
        ttk.Button(button_frame, text="불러오기", command=self._load_records).pack(
            side="left", padx=3
        )

        self.columns = [
            "id",
            "name",
            "birth_year",
            "gender",
            "height",
            "weight",
            "bmi",
            "status",
        ]
        self.table = ttk.Treeview(
            self.root, columns=self.columns, show="headings"
        )
        headings = [
            "식별번호",
            "이름",
            "생년",
            "성별",
            "키",
            "체중",
            "BMI",
            "상태",
        ]

        for column, heading in zip(self.columns, headings):
            self.table.heading(column, text=heading)
            self.table.column(column, width=100, anchor="center")

        self.table.column("id", width=130)
        self.table.pack(fill="both", expand=True, padx=10, pady=5)

    def _load_starting_data(self):
        """시작할 때 JSON 파일에서 정보를 읽습니다."""
        try:
            records = self.db.load("json")
            for record in records:
                self.manager.add(record)
        except (StorageError, ValueError) as error:
            messagebox.showerror("불러오기 오류", str(error))

    def _ask_for_record(self, record=None):
        """입력창을 띄워 사람 정보를 받아옵니다."""
        if record is None:
            old_values = ["", "", "", "", ""]
        else:
            old_values = [
                record.name,
                str(record.birth_year),
                record.gender,
                str(record.height),
                str(record.weight),
            ]

        name = simpledialog.askstring(
            "이름", "이름을 입력하세요.", initialvalue=old_values[0]
        )
        if name is None:
            return None

        year = simpledialog.askstring(
            "생년", "생년을 입력하세요.", initialvalue=old_values[1]
        )
        if year is None:
            return None

        gender = simpledialog.askstring(
            "성별", "성별을 입력하세요.", initialvalue=old_values[2]
        )
        if gender is None:
            return None

        height = simpledialog.askstring(
            "키", "키(cm)를 입력하세요.", initialvalue=old_values[3]
        )
        if height is None:
            return None

        weight = simpledialog.askstring(
            "체중", "체중(kg)을 입력하세요.", initialvalue=old_values[4]
        )
        if weight is None:
            return None

        try:
            return name, int(year), gender, float(height), float(weight)
        except ValueError:
            messagebox.showerror("입력 오류", "생년, 키, 체중을 숫자로 입력하세요.")
            return None

    def _add_record(self):
        """새 건강정보를 추가합니다."""
        values = self._ask_for_record()
        if values is None:
            return

        try:
            record = self.db.add_record(*values)
            self.manager.add(record)
            self._show_all_records()
            messagebox.showinfo("완료", "건강정보를 추가했습니다.")
        except ValueError as error:
            messagebox.showerror("입력 오류", str(error))

    def _get_selected_record(self):
        """표에서 선택한 레코드를 찾아 돌려줍니다."""
        selected = self.table.selection()
        if not selected:
            messagebox.showwarning("선택 필요", "표에서 정보를 먼저 선택하세요.")
            return None

        values = self.table.item(selected[0], "values")
        return self.manager.get_by_id(values[0])

    def _update_record(self):
        """선택한 건강정보를 수정합니다."""
        old_record = self._get_selected_record()
        if old_record is None:
            return

        values = self._ask_for_record(old_record)
        if values is None:
            return

        try:
            checked_record = HealthRecord(old_record.id, *values)
            self.manager.update(
                old_record.id,
                checked_record.name,
                checked_record.birth_year,
                checked_record.gender,
                checked_record.height,
                checked_record.weight,
            )
            self._show_all_records()
            messagebox.showinfo("완료", "건강정보를 수정했습니다.")
        except ValueError as error:
            messagebox.showerror("입력 오류", str(error))

    def _delete_record(self):
        """선택한 건강정보를 삭제합니다."""
        record = self._get_selected_record()
        if record is None:
            return

        answer = messagebox.askyesno("삭제 확인", "선택한 정보를 삭제할까요?")
        if answer:
            self.manager.delete(record.id)
            self._show_all_records()
            messagebox.showinfo("완료", "건강정보를 삭제했습니다.")

    def _search_records(self):
        """이름이나 식별번호를 검색합니다."""
        keyword = simpledialog.askstring("검색", "이름 또는 식별번호를 입력하세요.")
        if keyword is not None:
            records = self.manager.search(keyword)
            self._show_records(records)

    def _show_all_records(self):
        """전체 건강정보를 표에 표시합니다."""
        self._show_records(self.manager.get_all())

    def _show_average(self):
        """등록된 모든 사용자 건강정보의 평균을 보여줍니다."""
        statistics = self.manager.get_statistics()

        message = (
            f"등록 인원: {statistics['count']}명\n"
            f"평균 키: {statistics['height_avg']:.2f} cm\n"
            f"평균 체중: {statistics['weight_avg']:.2f} kg\n"
            f"평균 BMI: {statistics['bmi_avg']:.2f}"
        )
        messagebox.showinfo("평균 건강정보", message)

    def _show_records(self, records):
        """받은 레코드들을 표에 표시합니다."""
        for item in self.table.get_children():
            self.table.delete(item)

        for record in records:
            values = [
                record.id,
                record.name,
                record.birth_year,
                record.gender,
                record.height,
                record.weight,
                record.bmi,
                record.status,
            ]
            self.table.insert("", tk.END, values=values)

    def _save_records(self):
        """선택한 파일 형식으로 건강정보를 저장합니다."""
        self.db.records = self.manager.get_all()
        file_format = self.format_box.get()

        try:
            path = self.db.save(file_format)
            messagebox.showinfo("저장 완료", "저장 위치:\n" + str(path))
        except (StorageError, ValueError) as error:
            messagebox.showerror("저장 오류", str(error))

    def _load_records(self):
        """선택한 파일 형식에서 건강정보를 읽습니다."""
        answer = messagebox.askyesno(
            "불러오기 확인", "현재 목록을 파일 내용으로 바꿀까요?"
        )
        if not answer:
            return

        file_format = self.format_box.get()
        try:
            records = self.db.load(file_format)
            self.manager = HealthManager()
            for record in records:
                self.manager.add(record)
            self._show_all_records()
            messagebox.showinfo("불러오기 완료", "파일을 불러왔습니다.")
        except (StorageError, ValueError) as error:
            messagebox.showerror("불러오기 오류", str(error))


def main():
    root = tk.Tk()
    HealthGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
