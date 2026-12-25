import {useEffect, useState} from 'react';
import api from '../api/axios.js';
import {Link} from 'react-router';

export default function ProductList() {
    const [products, setProducts] = useState([]);
    const loadProducts = async()=>{
        const res=await api.get('/products');
        setProducts(res.data);
    }
    const deletedProduct = async(id)=>{
        try{
            await api.delete(`/products/delete/${id}`);
            alert('Product deleted successfully!');
            loadProducts();
        }catch(er){
            console.error('Error deleting product: ',er);
        }
    }
    useEffect(() => {
        loadProducts();
    }, []);

    return(
        <div className='max-w-4xl mx-auto mt-10'>
            <div className='flex justify-between items-center mb-6'>
                <h2 className='text-2xl font-bold'>Product List</h2>
                <Link to='/admin/products/add' className='bg-blue-500 text-white px-4 py-2 rounded'>
                    Add New Product
                </Link>
            </div>
            <table className='w-full table-auto border-collapse border border-gray-200'>
                <thead className='bg-gray-100'>
                    <th className='border border-gray-200 px-4 py-2'>Title</th>
                    <th className='border border-gray-200 px-4 py-2'>Price</th>
                    <th className='border border-gray-200 px-4 py-2'>Stock</th>
                    <th className='border border-gray-200 px-4 py-2'>Actions</th>
                </thead>
                <tbody>
                    {products.map((product)=>(
                        <tr key={product._id} className='text-center'>
                            <td className='border border-gray-200 px-4 py-2'>{product.title}</td>
                            <td className='border border-gray-200 px-4 py-2'>{product.price}</td>
                            <td className='border border-gray-200 px-4 py-2'>{product.stock}</td>
                            <td className='border border-gray-200 px-4 py-2'>
                                <div className="flex justify-center items-center gap-3">
                                <Link to={`/admin/products/update/${product._id}`} className='bg-blue-500 text-white px-4 py-2 rounded-md text-sm font-medium hover:bg-blue-600 transition duration-200'>
                                    Edit
                                </Link>
                                <button 
                                onClick={()=>deletedProduct(product._id)}
                                className='bg-red-500 text-white px-4 py-2 rounded-md text-sm font-medium hover:bg-red-600 transition duration-200'>
                                    Delete
                                </button>
                                </div>
                            </td>
                        </tr>
                    ))}
                </tbody>
            </table>
        </div>
    );
}