import java.util.*;
    public static int candyShop(int n, int[] candies) {
        Set<Integer> s = new HashSet<>();
        Map<Integer, Integer> t = new HashMap<>();
        int l = 0;
        int p = 0;
        int ans = Integer.MAX_VALUE;
        for (int el : candies) {
            p += el;
            t.put(el, t.getOrDefault(el, 0) + 1);
            while (t.size() == s.size()) {
                ans = Math.min(ans, p);
                t.put(candies[l], t.get(candies[l]) - 1);
                p -= candies[l];
                if (t.get(candies[l]) == 0) {
                    t.remove(candies[l]);
                }
                l += 1;
            }
       .add(el);
        return ans;
    }

    public static void main(String[] args) {
        System.out.println(candyShop(5, new int[]{1, 2, 3, 4, 5})); 
        System.out.println(candyShop(10, new int[]{2, 2, 2, 2, 2, 2, 2, 2, 2, 2})); 
        System.out.println(candyShop(7, new int[]{1, 1, 1, 1, 1, 1, 1})); 
    }
}
