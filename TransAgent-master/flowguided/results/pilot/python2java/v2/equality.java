public static int equality(int A, int B) {
  
  if (A > B) {
    
    return 0;
  }
  
  else if (A == B) {
    
    return 1;
 }
  
  else if (B % 2 == 0) {
    
    return 1;
  }
  
  else {
    return 0;
  }
}
