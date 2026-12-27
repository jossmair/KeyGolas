#pragma once
#include <string_view>

namespace keygolas_startup {
// Windows.ApplicationModel.StartupTaskState values; unknowns fail closed
// in the consumer rather than claiming success.
constexpr int kDisabled = 0;
constexpr int kEnabled = 2;

template<class Task>
int Apply(Task& task, std::wstring_view action) {
    const auto state = task.State();
    if (action == L"--status") return state;
    if (action == L"--enable") return state == kDisabled ? task.Enable() : state;
    if (action == L"--disable") return state == kEnabled ? task.Disable() : state;
    return 100;
}
}
