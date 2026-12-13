static int equality(int A, int B) {
    if (A > B) {
        return 0;
    }
    if (A == B) {
        return 1;
    }
    if (B % 2 == 0) {
        return 1;
    }
    return 0;
}
