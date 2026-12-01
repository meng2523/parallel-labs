// compat/pthread.h -- minimal POSIX threads emulation over Win32 for MSVC.
//
// The laboratory sources are written against the standard POSIX API
// (<pthread.h>, pthread_create/pthread_join/pthread_mutex_*/pthread_cond_*).
// On Linux they are built against the system implementation:
//     g++ -std=c++17 -O3 -pthread lab1_pthread.cpp
// On Windows there is no pthread implementation in the toolchain, so this
// header provides a thin, API-compatible layer; it is only visible on _WIN32
// because the build adds /I compat.  The sources themselves are untouched.
#ifndef DSH_PTHREAD_COMPAT_H
#define DSH_PTHREAD_COMPAT_H

#if defined(_WIN32)

#ifndef WIN32_LEAN_AND_MEAN
#define WIN32_LEAN_AND_MEAN
#endif
#ifndef NOMINMAX
#define NOMINMAX
#endif
#include <windows.h>
#include <cstddef>

extern "C" {

typedef struct pthread_ctx* pthread_t;

struct pthread_ctx {
    HANDLE handle;
    void* (*start_routine)(void*);
    void*  arg;
    void*  retval;
};

/* Slim reader/writer locks are statically initialisable, which lets
   PTHREAD_MUTEX_INITIALIZER behave like the POSIX macro. */
typedef struct { SRWLOCK lock; } pthread_mutex_t;
#define PTHREAD_MUTEX_INITIALIZER { SRWLOCK_INIT }

typedef struct { CONDITION_VARIABLE cv; } pthread_cond_t;
#define PTHREAD_COND_INITIALIZER { CONDITION_VARIABLE_INIT }

typedef struct { int unused; } pthread_attr_t;
typedef struct { int unused; } pthread_mutexattr_t;
typedef struct { int unused; } pthread_condattr_t;

inline DWORD WINAPI pthread__trampoline(LPVOID p) {
    pthread_ctx* c = static_cast<pthread_ctx*>(p);
    c->retval = c->start_routine(c->arg);
    return 0;
}

inline int pthread_create(pthread_t* thread, const pthread_attr_t*,
                          void* (*start_routine)(void*), void* arg) {
    pthread_ctx* c = new pthread_ctx();
    c->start_routine = start_routine;
    c->arg = arg;
    c->retval = nullptr;
    c->handle = CreateThread(nullptr, 0, pthread__trampoline, c, 0, nullptr);
    if (c->handle == nullptr) { delete c; return -1; }
    *thread = c;
    return 0;
}

inline int pthread_join(pthread_t thread, void** retval) {
    if (thread == nullptr) return -1;
    WaitForSingleObject(thread->handle, INFINITE);
    if (retval != nullptr) *retval = thread->retval;
    CloseHandle(thread->handle);
    delete thread;
    return 0;
}

inline unsigned long pthread_self(void) { return GetCurrentThreadId(); }

inline int pthread_mutex_init(pthread_mutex_t* m, const pthread_mutexattr_t*) {
    InitializeSRWLock(&m->lock); return 0;
}
inline int pthread_mutex_destroy(pthread_mutex_t*) { return 0; }
inline int pthread_mutex_lock(pthread_mutex_t* m) {
    AcquireSRWLockExclusive(&m->lock); return 0;
}
inline int pthread_mutex_unlock(pthread_mutex_t* m) {
    ReleaseSRWLockExclusive(&m->lock); return 0;
}

inline int pthread_cond_init(pthread_cond_t* c, const pthread_condattr_t*) {
    InitializeConditionVariable(&c->cv); return 0;
}
inline int pthread_cond_destroy(pthread_cond_t*) { return 0; }
inline int pthread_cond_wait(pthread_cond_t* c, pthread_mutex_t* m) {
    SleepConditionVariableSRW(&c->cv, &m->lock, INFINITE, 0); return 0;
}
inline int pthread_cond_signal(pthread_cond_t* c) {
    WakeConditionVariable(&c->cv); return 0;
}
inline int pthread_cond_broadcast(pthread_cond_t* c) {
    WakeAllConditionVariable(&c->cv); return 0;
}

}  // extern "C"

#endif  // _WIN32
#endif  // DSH_PTHREAD_COMPAT_H
