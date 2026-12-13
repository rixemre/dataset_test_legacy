import java.util.List;
    public static int minimumLevels(List<Integer> possible) {
        int s = (sum(possible) * 2) - possible.size();
        int pre = 0;
        for (int i = 0; i < possible.size() - 1; i++) {
            pre += (possible.get(i) == 1) ? 2 : -2;
            if (pre > s) {
                return i + 1;
           �}
        return -1;
    }

    public static int sum(List<Integer> list) {
        int sum = 0;
        for (int i : list) {
            sum += i;
        }
        return sum;
    }

    public static void main(String[] args) {
        
        System.out.println(minimumLevels(List.of(0, 0, 0, 0))); 
        System.out.println(minimumLevels(List.of(1, 1, 1, 1))); 
        System.out.println(minimumLevels(List.of(1, 0, 0, 0))); 
    }
}
