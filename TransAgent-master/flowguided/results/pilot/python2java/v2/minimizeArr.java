import java.util.List;
    static int minimizeArr(int n, List<Integer> arr) {
        int min_element = Integer.MAX_VALUE;
        for (int num : arr) {
            min_element = Math.min(min_element, num);
        }

        
        if (arr.contains(min_element)) {
            int count = (int) arr.stream().filter(i -> i == min_element).count();

            
            for (int el : arr) {
                
                if (el % min_element != 0) {
                    return 1;
                }
            }

            
            return (count + 1) / 2;
        }

        return 1;
    }
