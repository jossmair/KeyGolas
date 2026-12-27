// Standalone platform-independent test of commands against a fake StartupTask.
#include "../installer/msix/StartupPolicy.h"
#include <cassert>
#include <initializer_list>

struct FakeTask {
    int state;
    int enabled = 0;
    int disabled = 0;
    int State() const { return state; }
    int Enable() { ++enabled; return state = 2; }
    int Disable() { ++disabled; return state = 0; }
};

int main() {
    using keygolas_startup::Apply;
    FakeTask ordinary{0};
    assert(Apply(ordinary, L"--status") == 0);
    assert(Apply(ordinary, L"--enable") == 2);
    assert(Apply(ordinary, L"--enable") == 2);
    assert(Apply(ordinary, L"--disable") == 0);
    assert(Apply(ordinary, L"--disable") == 0);
    assert(ordinary.enabled == 1 && ordinary.disabled == 1);
    for (int state : {1, 3, 4}) {
        FakeTask managed{state};
        assert(Apply(managed, L"--enable") == state);
        assert(Apply(managed, L"--disable") == state);
        assert(managed.enabled == 0 && managed.disabled == 0);
    }
}
