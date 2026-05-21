# 导入所需模块
from collections.abc import Callable
from dataclasses import dataclass, field

from nicegui import ui


# 表示单个待办事项的数据类
@dataclass
class TodoItem:
    name: str          # 事项名称
    done: bool = False # 是否已完成


# 表示整个待办列表的数据类
@dataclass
class ToDoList:
    title: str                # 列表标题（例如“我的周末”）
    on_change: Callable       # 列表发生改变时的回调函数（用于刷新界面）
    items: list[TodoItem] = field(default_factory=list)  # 待办事项列表

    # 添加新事项
    def add(self, name: str, done: bool = False) -> None:
        self.items.append(TodoItem(name, done))
        self.on_change()      # 通知界面更新

    # 删除指定事项
    def remove(self, item: TodoItem) -> None:
        self.items.remove(item)
        self.on_change()      # 通知界面更新


def root():
    # 使用 @ui.refreshable 装饰器，使该函数内部 UI 可以通过调用 refresh() 方法刷新
    @ui.refreshable
    def todo_ui():
        """动态显示待办列表的界面部分"""
        if not todos.items:
            # 列表为空时显示提示
            ui.label('列表为空。').classes('mx-auto')
            return
        # 显示进度条：已完成数量 / 总数量
        ui.linear_progress(
            sum(item.done for item in todos.items) / len(todos.items),
            show_value=False
        )
        # 显示已完成/剩余数量的统计行
        with ui.row().classes('justify-center w-full'):
            ui.label(f'已完成：{sum(item.done for item in todos.items)}')
            ui.label(f'剩余：{sum(not item.done for item in todos.items)}')
        # 遍历每个待办事项，生成一行 UI
        for item in todos.items:
            with ui.row().classes('items-center'):
                # 复选框：绑定到 item.done，改变时刷新整个 todo_ui
                ui.checkbox(value=item.done, on_change=todo_ui.refresh) \
                    .bind_value(item, 'done') \
                    .mark(f'checkbox-{item.name.lower().replace(" ", "-")}')
                # 文本输入框：绑定到 item.name，可编辑事项名称
                ui.input(value=item.name).classes('flex-grow').bind_value(item, 'name')
                # 删除按钮：点击时从 todos 中移除当前事项
                ui.button(
                    on_click=lambda item=item: todos.remove(item),
                    icon='delete'
                ).props('flat fab-mini color=grey')

    # 创建待办列表实例，标题为“我的周末”，列表改变时刷新 todo_ui
    todos = ToDoList('我的周末', on_change=todo_ui.refresh)
    # 添加几个示例事项
    todos.add('订披萨', done=True)     # 已完成示例
    todos.add('新 NiceGUI 发布')
    todos.add('打扫房子')
    todos.add('给妈妈打电话')

    # 使用卡片组件构建主界面，宽度固定
    with ui.card().classes('w-80 items-stretch'):
        # 动态显示列表标题（绑定到 todos.title）
        ui.label().bind_text_from(todos, 'title').classes('text-semibold text-2xl')
        # 显示待办列表界面
        todo_ui()
        # 输入框：用于添加新事项，占位文字为“新项目”
        add_input = ui.input('新项目').classes('mx-12').mark('new-item')
        # 按下回车键时：添加当前输入内容，然后清空输入框
        add_input.on('keydown.enter', lambda: todos.add(add_input.value))
        add_input.on('keydown.enter', lambda: add_input.set_value(''))
