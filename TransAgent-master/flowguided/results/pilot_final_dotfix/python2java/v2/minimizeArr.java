import java.util.List;
    static int minimizeArr(int n, List<Integer> arr) {
        int min_element = arr.stream().min(Integer::compare).get();
        

        if (arr.stream().filter(i -> i == min_element).count() == 1) {
            
            
            return 1;
        } else {
            
            long count = arr.stream().filter(i -> i == min_element).count();
            
            for (int el : arr) {
                
                if (el % min_element != 0) {
                    
                    return 1;
                }
            }
            
            return (int) ((count + 1) / 2);
        }
    }
