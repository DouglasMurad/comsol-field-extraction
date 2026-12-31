import com.comsol.model.*;
import com.comsol.model.util.ModelUtil;
import java.io.*;
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.util.List;

// Batch entry point. The job is data, never generated Java source.
public class Plane {
    public static void main(String[] args) throws Exception {
        List<String> job = Files.readAllLines(Paths.get("job.txt"), StandardCharsets.UTF_8);
        Model m = ModelUtil.load("FieldSample", job.get(0));
        try {
            String[] expressions = job.subList(4, job.size()).toArray(new String[0]);
            List<String> lines = Files.readAllLines(Paths.get("points.txt"), StandardCharsets.UTF_8);
            int count = lines.size();
            double[][] points = new double[3][count];
            for (int j=0; j<count; j++) {
                String[] values = lines.get(j).split(",");
                for (int k=0; k<3; k++) points[k][j] = Double.parseDouble(values[k]);
            }
            m.result().numerical().create("fxsample", "Interp");
            NumericalFeature n = m.result().numerical("fxsample");
            n.set("data", job.get(1));
            n.set("coord", points);
            n.set("expr", expressions);
            n.set("ext", 0.0);
            if (!job.get(2).equals("0")) n.set("outersolnum", Integer.parseInt(job.get(2)));
            n.set("solnum", new int[]{Integer.parseInt(job.get(3))});
            double[][][] data = n.getData();
            if (data.length != expressions.length) throw new IOException("Expression count");
            try (BufferedWriter out = new BufferedWriter(new FileWriter("samples.tmp"))) {
                for (double[][] block : data) {
                    if (block.length != 1 || block[0].length != count)
                        throw new IOException("Unexpected interpolation shape");
                    for (double value : block[0]) {
                        out.write(Double.toString(value));
                        out.newLine();
                    }
                }
            }
        } finally {
            ModelUtil.remove("FieldSample");
        }
        Files.move(Paths.get("samples.tmp"), Paths.get("samples.txt"));
    }
}
