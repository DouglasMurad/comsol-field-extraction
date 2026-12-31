import com.comsol.model.*;
import com.comsol.model.util.*;
public class SphereDemo {
 public static void main(String[] args) throws Exception {
 Model m=ModelUtil.create("Fixture");
 m.modelNode().create("comp1");
 m.geom().create("geom1",3);
 m.geom("geom1").lengthUnit("um");
 m.geom("geom1").feature().create("blk1","Block");
 m.geom("geom1").feature("blk1").set("size",new double[]{6,6,6});
 m.geom("geom1").feature("blk1").set("pos",new double[]{-3,-3,-3});
 m.geom("geom1").feature().create("sph1","Sphere");
 m.geom("geom1").feature("sph1").set("r",1.0);
 m.geom("geom1").run();
 m.material().create("mat1","Common");
 m.material("mat1").propertyGroup("def").set("relpermittivity","1");
 m.material().create("mat2","Common");
 m.material("mat2").selection().set(2);
 m.material("mat2").propertyGroup("def").set("relpermittivity","4");
 m.physics().create("es","Electrostatics","geom1");
 m.physics("es").create("pot1","ElectricPotential",2);
 m.physics("es").feature("pot1").selection().set(new int[]{1,2,3,4,5,14});
 m.physics("es").feature("pot1").set("V0","-1[V/um]*z*(1-0.5*(1[um]/sqrt(x^2+y^2+z^2))^3)");
 m.mesh().create("mesh1","geom1");
 m.mesh("mesh1").feature().create("size1","Size");
 m.mesh("mesh1").feature("size1").selection().geom("geom1",3);
 m.mesh("mesh1").feature("size1").selection().set(2);
 m.mesh("mesh1").feature("size1").set("custom","on");
 m.mesh("mesh1").feature("size1").set("hmaxactive","on");
 m.mesh("mesh1").feature("size1").set("hmax","0.13");
 m.mesh("mesh1").feature().create("tet1","FreeTet");
 m.mesh("mesh1").run();
 m.study().create("std1");
 m.study("std1").feature().create("stat","Stationary");
 m.study("std1").run();
 m.save("sphere.mph");
 }
}
