import java.util.*;
static ArrayList<Integer> resultArray(ArrayList<Integer> nums) {
    ArrayList<Integer> a = new ArrayList<Integer>(Collections.nCopies(1, nums.get(0)));
    ArrayList<Integer> b = new ArrayList<Integer>(Collections.nCopies(1, nums.get(1)));
    for (int i = 2; i < nums.size(); i++) {
        (a.get(a.size() - 1) > b.get(b.size() - 1) ? a : b).add(nums.get(i));
    }
    a.addAll(b);
    return a;
}
