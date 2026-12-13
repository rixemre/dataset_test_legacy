import java.util.List;
    static int minimizeArr(int n, List<Integer> arr) {
        int min_element = Collections.min(arr);
        if (Collections.frequency(arr, min_element) == 1) {
            return 1;
        } else {
            int count = Collections.frequency(arr, min_element);
            for (int el : arr) {
                if (el % min_element != 0) {
                    return 1;
                }
            }
            return (count + 1) / 2;
        }
    }
