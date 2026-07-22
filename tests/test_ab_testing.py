from ecompulse.ab_testing import two_proportion_z_test,required_sample_size_for_proportion
def test_prop():
    r=two_proportion_z_test(500,10000,560,10000);assert r.relative_lift>0 and 0<=r.p_value<=1 and r.ci_low<r.absolute_lift<r.ci_high
def test_n():assert required_sample_size_for_proportion(.05,.08)>10000
