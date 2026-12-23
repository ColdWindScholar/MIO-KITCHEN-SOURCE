#define PY_SSIZE_T_CLEAN
#include <Python.h>

static PyObject* c_extract(PyObject* self, PyObject* args) {
    const char* filepath;
    const char* output;

    if (!PyArg_ParseTuple(args, "ss", &filepath, &output)) {
        return NULL;
    }
    /* Stub: kept for binary compatibility; no-op. */
    (void)filepath;
    (void)output;
    Py_RETURN_NONE;
}

static PyMethodDef MioCoreMethods[] = {
    {"extract", c_extract, METH_VARARGS, "extract cpb files (stub)"},
    {NULL, NULL, 0, NULL}
};

static struct PyModuleDef mio_core_module = {
    PyModuleDef_HEAD_INIT,
    "mio_core",
    NULL,
    -1,
    MioCoreMethods
};

PyMODINIT_FUNC PyInit_mio_core(void) {
    return PyModule_Create(&mio_core_module);
}
