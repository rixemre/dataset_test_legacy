static int minimumPushes2(String word) {
    int k = word.length() / 8;
    int rem = word.length() % 8;
    return (k * 4 + rem) * (k + 1);
}
